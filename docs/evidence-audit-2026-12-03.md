# Evidence reconciliation and observation — 3 December 2026

Scope: synthetic advisory software only. Reference source commit: `10fa4d114e086f1b804c288d6fdb6a7e90e5787b`. Engine SHA-256: `e4064c738eb7e201d3bd10389748fa34ae2b467cfe5833e0621c9297d74b1d63`. Python 3.12.16, pytest 8.3.5, Linux execution environment. No hardware, HIL, flight, customer data or physical cost was measured. The reference engine is unchanged by this audit.

## Claim–source reconciliation

| Claim | Audited result | Source and boundary |
|---|---|---|
| README: 34 camera tests | Historical PR #12 baseline; current full suite has 75 pytest items: 52 camera + 20 scope + 3 original change-impact | [Main CI 44112317197](https://github.com/HAKOSARI/sakarya-aerospace--engineering-showcase/actions/runs/44112317197), push at `10fa4d114e`; fresh local baseline also passed 75 |
| 75 tests in 0.16 s | Confirmed in that CI log, not a fixed product characteristic | Local first run: 75 in 0.08 s; observation below measures subprocess wall time including collection/startup |
| 961 tests | Incorrect wording: 961 scope pairs are looped inside one pytest item | `tests/test_scope_evidence.py::test_all_961_nonempty_scope_pairs` |
| R7 proposed only | R7 is active on main, before R6 | `src/camera_evidence.py`: R1 → R2 → R3 → R4 → R5 → R7 → R6 |
| 11 core mutants + canary killed | Historical PR CI confirmed; fresh local main run confirms 11/11 core and separate canary | [PR CI 44101771705](https://github.com/HAKOSARI/sakarya-aerospace--engineering-showcase/actions/runs/44101771705) has head `51c7b4975393dded6f382c6c054130ab3b165fc0`, merge checkout `82445d4`; engine SHA-256 equals main. [Fresh raw mutation results](../audit-results/2026-12-03/mutations.json) |
| Canary improves quality score | False; execution control only, excluded from the 11-mutant denominator | `mutation/run_mutations.py` checks it separately |
| R1–R7 cryptographically seals evidence | The engine compares supplied config strings and metadata; it does not hash actual evidence bytes or establish origin/authenticity | Hash integrity must be independently bound to source/version/receipts. A matching digest verifies byte equality against its reference; it needs an independently trusted source |
| Zero wrong REUSE risk | Only zero observed false REUSE in the finite synthetic cases below | Not an estimate or guarantee of physical/operational risk |
| HIL/field test cost savings | Potential value proposition, not measured result | No physical costs, setup times or ground truth supplied |

## Independent R1–R7 control

A separate [oracle](../examples/change-impact-demo/audit/independent_check.py) imports only the engine data classes and function, not its fixture generator or existing tests. It uses 43 explicitly expected scenarios and all 961 nonempty scope pairs with an integer-bitmask oracle. Each is evaluated with approval metadata both false and true. Date is fixed at 2026-12-03; no random seed is used because the enumeration is deterministic.

| Measure | Result |
|---|---:|
| Authored scenario rows | 43 |
| Scope pairs | 961 |
| Total evaluations, both approval states | 2,008 |
| Expected decision/rule mismatches | 0 |
| False REUSE decisions | 0 |
| `accepted=False` | 2,008 / 2,008 (100%) |

[Raw independent expected/actual rows](../audit-results/2026-12-03/independent.json). Acceptance criterion: every outcome/rule matches the independently specified expectation, no false REUSE, and no automatic acceptance. This is an independently authored software oracle, not independent personnel certification or proof that input metadata is true.

## Regression selection observation

The new [21-item selection](../examples/change-impact-demo/audit/selection.json) was fixed before mutation results were run, based on test purposes. It is **not** the historical `selection.json`, which was unavailable during the initial 21-item experiment. SHA-256: `108df02583d0c85b913d896e81ae3d41923009c2f38f5c943a8a12e1bbb7c583`. Full and selected tests run against identical isolated changes: 11 existing core mutants plus a separate canary. Five clean baseline pairs alternate execution order. Timing includes Python/pytest startup, collection and, for selection, reading/parsing the frozen selection. One-time human selector design and environment provisioning are not amortized; physical setup costs are unknown.

| Measure | Full suite | Frozen subset |
|---|---:|---:|
| Pytest items | 75 | 21 |
| Clean median wall time, five paired runs | 0.230268 s | 0.235971 s |
| Selection read/parse median, included above | 0 s | 0.0000374 s |
| Detected core mutants | 11 / 11 | 11 / 11 |
| Missed core mutants | 0 | 0 |
| APFD, uniform mutant weights | 0.701212 | 0.742424 |
| Illustrative priority-weighted APFD | 0.662759 | 0.710181 |
| Measured physical-risk-weighted APFD | NOT MEASURED | NOT MEASURED |

No speedup was demonstrated: the selected median was about 2.5% longer. Five short local repetitions do not establish statistical significance. APFD uses executed test order and first assertion failure, not elapsed-time savings: `1 − Σ(TF_i)/(n*m) + 1/(2*n)`. The weighted variant replaces each term with the predeclared mutant priority weight. Weights R1/R3/R4/R7=3, R2/R5=2, R6=1 are illustrative ordinal priorities, **not** physical probabilities, customer risk or calibrated severity. Canary is excluded from both metrics. APFD is left undefined if any core fault is missed. Different suite sizes and pre-existing mutants limit comparative interpretation; this is not a held-out fault benchmark.

The subset omitted **39 failing test occurrences across the 11 mutations**, representing 20 distinct failing test IDs. It still detected all 11 faults. Thus “zero missed faults” must never be relabeled “zero missed failing tests.”

| Mutation | Full failed tests | Selected failed tests | Omitted failing tests | Missed mutant |
|---|---:|---:|---:|---:|
| R1_disable | 5 | 3 | 2 | 0 |
| R2_disable | 4 | 2 | 2 | 0 |
| R3_unsafe_reuse | 9 | 3 | 6 | 0 |
| R4_drop_config_hash | 6 | 2 | 4 | 0 |
| R5_disable | 4 | 3 | 1 | 0 |
| R6_wrong_label | 10 | 4 | 6 | 0 |
| R7_disable | 8 | 4 | 4 | 0 |
| R7_nonempty_intersection | 10 | 4 | 6 | 0 |
| R7_subset_direction_swapped | 8 | 4 | 4 | 0 |
| R7_subset_to_equality | 2 | 2 | 0 | 0 |
| R7_wrong_label | 8 | 4 | 4 | 0 |

[Full timing, test order, failure IDs and logs](../audit-results/2026-12-03/observation.json). No production test skipping is enabled.

## Independent repeat and comparison to the November selection

The original decision table reproduced the archived 2,008 result rows byte for byte (Git blob `f8804ec392fd9297b11aba549e23b89881180c10`). The maintained camera and scope modules are the two-module selection documented in [PR #23](https://github.com/HAKOSARI/sakarya-aerospace--engineering-showcase/pull/23). It retained all 26 previously observed failures on the pre-fix engine. The new paired experiments used the same 11 core mutations with a separate canary in each arm. Failures below count distinct (mutation, test ID) pairs.

| Paired replay at 10fa4d114e | Failing pairs found, full / selection | Omitted pairs | Clean median, full / selection (s) | Selector read median (s, included) | Total for 11 changed runs, full / selection (s) | Weighted APFD, full / selection |
|---|---:|---:|---:|---:|---:|---:|
| [21 individual items](../audit-results/2026-12-03/recheck/21-items.json) | 74 / 35 | 39 (20 distinct tests) | 0.2399 / 0.2214 | 0.0000312 | 2.8679 / 2.5258 | 0.6628 / 0.7102 |
| [72 items in two modules](../audit-results/2026-12-03/recheck/72-items.json) | 74 / 74 | 0 | 0.2099 / 0.2589 | 0.0000324 | 2.6922 / 2.4624 | 0.6628 / 0.6659 |

All three strategies detected every core mutant. Timings include suite startup, collection, execution and selector parsing for a selected suite. Each row has its own 75-item control. The direction of the clean 21-item timing difference reversed on repetition. The weighted APFD uses the illustrative rule priorities documented above. This experiment measures software detection order. Physical risk and HIL time savings require their own measurements.

To repeat the 72-item arm, place the [two-module adapter](../audit-results/2026-12-03/recheck/two-module-adapter.json) beside a copy of the published observation runner as `selection.json` in an isolated checkout. Keep the demo layout and source pinned to the baseline. Its module order matches PR #23. The adapter hash and parsing times belong to the adapter used in the replay. Each result file records the five paired clean times, every failed node and its execution position per mutation.

## Evidence Vault classification and literature index

Use separate fields: `input_origin` (real/synthetic/unknown), `perturbation` (none/software-injected/observed-physical), `verification_environment`, `artifact_sha256`, `source_version`, `ground_truth_basis`, and `claim_limit`. Real recorded input plus software injection remains a synthetic perturbation; it is not a physical fault experiment.

| Source | Checked primary material | Applicable methodological note | Evidence limit |
|---|---|---|---|
| [arXiv:2611.31667 / author toolkit](https://github.com/davidepossenti/AV-SensorFault-Toolkit) | [Indexed arXiv abstract](https://arxiv.org/abs/2611.31667) and author README at blob `1bd5b157fbbaccfe028afa72426c5a3206cef81d` | Index hardware, environmental, calibration, software, synergistic categories; retain input provenance, seeds and severity labels | Boreas recordings receive software-injected perturbations. No SUHAVX physical calibration or toolkit run is included |
| [Visual oracle, DOI 10.3390/app162311742](https://www.mdpi.com/2076-3417/16/23/11742) | Publisher full text | Preserve calibration/holdout separation and false-positive counts; visual similarity is not automatically correctness | Video-conference/image software evaluation; external findings are not SUHAVX sensor or HIL results |
| [LLM mutation, DOI 10.1145/3805038](https://discovery.ucl.ac.uk/id/eprint/10223970/) | Author institutional record and abstract | Report non-compilable, duplicate and equivalent mutants separately; do not inflate a kill rate by conflating invalid mutants with kills | External Java benchmark study; not a SUHAVX experiment. No LLM-generated mutants used in this audit |

For the current fixed catalog, report selected mutants and canary separately; the existing harness identifies INVALID, ERROR, CRASHED, TIMEOUT, SURVIVED and KILLED. This audit does not claim an automated equivalence proof or exhaustive duplicate/equivalent-mutant census. Future generated catalogs must log raw count, excluded categories, reviewed exclusions and the precise valid-mutant denominator.

## Presentation wording

“SUHAVX makes evidence applicability and change-driven verification decisions traceable. In this fixed synthetic audit, 2,008 decisions produced no erroneous reuse recommendation and preserved the human-acceptance boundary. The goal is to help avoid unjustified repetition of expensive laboratory, HIL and field verification; physical savings and operational risk reduction remain to be measured.”
