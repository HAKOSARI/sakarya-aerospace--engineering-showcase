"""Compare a frozen selection against the complete suite in isolated copies."""
import hashlib
import json
import os
from pathlib import Path
import py_compile
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

DEMO = Path(__file__).resolve().parents[1]
REPO = DEMO.parents[1]
PLUGIN = '''import json, os
rows = []
def pytest_runtest_logreport(report):
    if report.when == 'call':
        rows.append({'id': report.nodeid, 'outcome': report.outcome, 'seconds': report.duration})
def pytest_sessionfinish(session, exitstatus):
    with open(os.environ['AUDIT_RESULT'], 'w') as f:
        json.dump({'exitstatus': int(exitstatus), 'rows': rows}, f)
'''


def run_tests(work, selected, selector_file):
    start = time.perf_counter()
    selectors = json.loads(selector_file.read_text())['selectors'] if selected else ['tests']
    selection_s = time.perf_counter() - start if selected else 0.0
    output = work / 'audit-result.json'
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'PYTEST_DISABLE_PLUGIN_AUTOLOAD': '1',
           'PYTHONPATH': str(work), 'AUDIT_RESULT': str(output)}
    start = time.perf_counter()
    p = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-p', 'audit_capture', '-p', 'no:cacheprovider', *selectors],
                       cwd=work, env=env, capture_output=True, text=True, timeout=90)
    elapsed = time.perf_counter() - start
    if p.returncode not in (0, 1) or not output.exists():
        raise RuntimeError(p.stdout + p.stderr)
    data = json.loads(output.read_text())
    if any(r['outcome'] not in ('passed', 'failed') for r in data['rows']):
        raise RuntimeError('Unexpected skipped or errored test')
    data.update(selection_seconds=selection_s, subprocess_seconds=elapsed,
                total_seconds=elapsed + selection_s, log=p.stdout + p.stderr)
    return data


def metric(runs, mode, weights):
    n = len(runs[0][mode]['rows'])
    weighted_position = 0
    for row in runs:
        failures = [i + 1 for i, test in enumerate(row[mode]['rows']) if test['outcome'] == 'failed']
        if not failures:
            return None  # Classic APFD is not valid when faults remain undetected.
        weighted_position += weights[row['rule']] * min(failures)
    return 1 - weighted_position / (n * sum(weights[r['rule']] for r in runs)) + 1 / (2 * n)


def main(output):
    output.mkdir(parents=True, exist_ok=True)
    selection = Path(__file__).with_name('selection.json')
    config = json.loads(selection.read_text())
    mutants = [json.loads(p.read_text()) for p in sorted((DEMO / 'mutation/mutants').glob('*.json'))]
    rows, controls = [], []
    with tempfile.TemporaryDirectory(prefix='suhavx-observation-') as tmp:
        work = Path(tmp) / 'repo' / 'examples/change-impact-demo'
        shutil.copytree(REPO, work.parents[1], ignore=shutil.ignore_patterns('.git', '__pycache__', '.pytest_cache', 'results'))
        (work / 'audit_capture.py').write_text(PLUGIN)
        source = (work / 'src/camera_evidence.py').read_text()
        for i in range(5):
            pair = {}
            for mode in (('full', 'selected') if i % 2 == 0 else ('selected', 'full')):
                pair[mode] = run_tests(work, mode == 'selected', selection)
                if pair[mode]['exitstatus']:
                    raise RuntimeError('Clean baseline did not pass')
            controls.append(pair)
        for i, mutant in enumerate(mutants):
            target = work / mutant['file']
            original = target.read_text()
            if original.count(mutant['old']) != 1:
                raise RuntimeError('Mutation is not applicable: ' + mutant['id'])
            target.write_text(original.replace(mutant['old'], mutant['new']))
            py_compile.compile(str(target), cfile=str(work / 'check.pyc'), doraise=True)
            pair = {'id': mutant['id'], 'rule': mutant['rule']}
            for mode in (('full', 'selected') if i % 2 == 0 else ('selected', 'full')):
                pair[mode] = run_tests(work, mode == 'selected', selection)
            full = {r['id'] for r in pair['full']['rows'] if r['outcome'] == 'failed'}
            selected = {r['id'] for r in pair['selected']['rows'] if r['outcome'] == 'failed'}
            pair.update(full_failures=len(full), selected_failures=len(selected),
                        omitted_failing_test_ids=sorted(full - selected),
                        missed_mutant=bool(full and not selected))
            rows.append(pair)
            target.write_text(original)
        if (work / 'src/camera_evidence.py').read_text() != source:
            raise RuntimeError('Source restoration failed')
    core = [r for r in rows if r['id'] != 'CANARY']
    summary = {'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip(),
               'selection_sha256': hashlib.sha256(selection.read_bytes()).hexdigest(),
               'python': sys.version.split()[0], 'evidence_class': 'SYNTHETIC_SOFTWARE_ONLY',
               'core_mutants': len(core), 'missed_mutants': sum(r['missed_mutant'] for r in core),
               'omitted_failure_occurrences': sum(len(r['omitted_failing_test_ids']) for r in core),
               'baseline_repetitions': len(controls)}
    for mode in ('full', 'selected'):
        summary[mode] = {'tests': len(controls[0][mode]['rows']),
                         'baseline_median_wall_seconds': statistics.median(r[mode]['total_seconds'] for r in controls),
                         'selection_median_seconds': statistics.median(r[mode]['selection_seconds'] for r in controls),
                         'apfd': metric(core, mode, {k: 1 for k in config['synthetic_priority_weights']}),
                         'illustrative_weighted_apfd': metric(core, mode, config['synthetic_priority_weights'])}
    (output / 'observation.json').write_text(json.dumps({'summary': summary, 'clean_controls': controls, 'mutations': rows}, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
