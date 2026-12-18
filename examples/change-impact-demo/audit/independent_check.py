"""Independent synthetic oracle: no imports from repository fixtures/tests."""
import hashlib
import json
import sys
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEMO / 'src'))
from camera_evidence import ChangeBaseline, Evidence, RequirementCase, recommend


def run():
    today = date(2026, 12, 3)
    base = ChangeBaseline(frozenset(), 'IF-A', 'CFG-A', today)
    ev = Evidence('AUDIT-E', 'AUDIT-T', 'IF-A', 'CFG-A', today, 'PASS',
                  tested_scope=frozenset({'EO_CAMERA'}))
    case = RequirementCase('AUDIT-R', frozenset({'DEP-A'}), ev,
                           frozenset({'EO_CAMERA'}))
    # Expected decisions are authored here, never obtained from the engine.
    table = [
        ('valid', {}, {}, {}, 'REUSE', 'R6'),
        ('fail', {'result': 'FAIL'}, {}, {}, 'REVIEW', 'R1'),
        ('inconclusive', {'result': 'INCONCLUSIVE'}, {}, {}, 'REVIEW', 'R1'),
        ('dependency', {}, {}, {'changed_items': frozenset({'DEP-A'})}, 'REVERIFY', 'R2'),
        ('interface', {'interface_version': 'IF-B'}, {}, {}, 'REVERIFY', 'R3'),
        ('config', {'config_hash': 'CFG-B'}, {}, {}, 'REVERIFY', 'R3'),
        ('date-missing', {'date': None}, {}, {}, 'REVIEW', 'R4'),
        ('future', {'date': today + timedelta(days=1)}, {}, {}, 'REVIEW', 'R5'),
        ('age-365', {'date': today - timedelta(days=365)}, {}, {}, 'REUSE', 'R6'),
        ('age-366', {'date': today - timedelta(days=366)}, {}, {}, 'REVIEW', 'R5'),
        ('scope-gap', {}, {'requirement_scope': frozenset({'EO_CAMERA', 'IR_CAMERA'})}, {}, 'REVERIFY', 'R7'),
        ('fail-before-change', {'result': 'FAIL', 'evidence_id': ''}, {}, {'changed_items': frozenset({'DEP-A'})}, 'REVIEW', 'R1'),
        ('change-before-missing', {'interface_version': ''}, {}, {'changed_items': frozenset({'DEP-A'})}, 'REVERIFY', 'R2'),
        ('mismatch-before-missing', {'interface_version': '', 'config_hash': 'CFG-B'}, {}, {}, 'REVERIFY', 'R3'),
        ('stale-before-scope', {'date': today - timedelta(days=366)}, {'requirement_scope': frozenset({'IR_CAMERA'})}, {}, 'REVIEW', 'R5'),
    ]
    for field in ('evidence_id', 'test_id', 'interface_version', 'config_hash'):
        for label, value in [('none', None), ('empty', ''), ('space', ' \t\n'), ('nbsp', '\u00a0')]:
            table.append((f'{field}-{label}', {field: value}, {}, {}, 'REVIEW', 'R4'))
    for field in ('interface_version', 'config_hash'):
        for label, value in [('none', None), ('empty', ''), ('space', ' \t\n')]:
            table.append((f'target-{field}-{label}', {}, {}, {field: value}, 'REVIEW', 'R4'))
    for label, value in [('missing', None), ('empty', frozenset()), ('unknown', frozenset({'UNKNOWN'}))]:
        table.append((f'tested-scope-{label}', {'tested_scope': value}, {}, {}, 'REVIEW', 'R4'))
        table.append((f'required-scope-{label}', {}, {'requirement_scope': value}, {}, 'REVIEW', 'R4'))
    rows = []
    def check(label, ec, cc, bc, outcome, rule):
        for approval in (False, True):
            decision = recommend(replace(case, evidence=replace(ev, **ec, human_approval=approval), **cc), replace(base, **bc))
            rows.append({'case': label, 'approval': approval, 'expected': [outcome, rule],
                         'actual': [decision.outcome, decision.rule_id], 'accepted': decision.accepted})
    for row in table:
        check(*row)
    vocab = ('EO_CAMERA', 'IR_CAMERA', 'GIMBAL', 'LASER_RANGEFINDER', 'MISSION_COMPUTER')
    for required in range(1, 32):
        for tested in range(1, 32):
            rs = frozenset(v for bit, v in enumerate(vocab) if required & (1 << bit))
            ts = frozenset(v for bit, v in enumerate(vocab) if tested & (1 << bit))
            covered = required & tested == required  # integer-mask oracle, not set subtraction
            check(f'scope-{required}-{tested}', {'tested_scope': ts}, {'requirement_scope': rs}, {},
                  'REUSE' if covered else 'REVERIFY', 'R6' if covered else 'R7')
    result = {'evidence_class': 'SYNTHETIC_SOFTWARE_ONLY', 'evaluation_date': today.isoformat(),
              'source_sha256': hashlib.sha256((DEMO / 'src/camera_evidence.py').read_bytes()).hexdigest(),
              'table_scenarios': len(table), 'scope_pairs': 961, 'evaluations': len(rows),
              'mismatches': sum(r['expected'] != r['actual'] for r in rows),
              'false_reuse': sum(r['actual'][0] == 'REUSE' and r['expected'][0] != 'REUSE' for r in rows),
              'accepted_false': sum(r['accepted'] is False for r in rows), 'rows': rows}
    return result


if __name__ == '__main__':
    result = run()
    Path(sys.argv[1]).write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'rows'}))
    sys.exit(bool(result['mismatches'] or result['false_reuse'] or result['accepted_false'] != result['evaluations']))
