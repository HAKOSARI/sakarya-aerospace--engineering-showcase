# Contributing

This repository is a curated public engineering showcase.

Contributions should be technically clear, reproducible where practical, and explicit about assumptions and evidence provenance.

Before proposing a change:

1. Keep examples synthetic or based on clearly public information.
2. Do not include customer, supplier, controlled or proprietary internal data.
3. Distinguish formal verification methods (Inspection, Analysis, Demonstration, Test) from environments such as SIL, HIL, bench or flight.
4. Do not claim certification, qualification, accreditation or flight-worthiness unless the public evidence actually supports that claim.
5. State assumptions, configuration, acceptance criteria and limitations.
6. Add or update tests for executable examples.

Pull Requests are preferred for non-trivial changes so that the reasoning and review history remain visible.

## First contribution — student quick start

You do **not** need to be added as a repository collaborator to contribute. A GitHub account is sufficient.

1. Browse the [roadmap](ROADMAP.md) and [open issues](https://github.com/HAKOSARI/sakarya-aerospace--engineering-showcase/issues). Start with an issue tagged `good first issue`.
2. Leave a short comment on the issue indicating what you would like to try. Ask questions when requirements are unclear.
3. Use **Fork** on GitHub, then clone your fork. Create a separate branch for your change.
4. Make one small improvement: clarify a paragraph, translate terminology, improve a diagram, add a *synthetic* test or describe an onboarding blocker.
5. If you changed Python code, run the relevant documented tests. Include commands/results you actually ran; do not claim CI passed before it runs.
6. Push your branch and open a Pull Request to this repository. Link the issue number and describe what changed, how it was checked and any limitations.
7. Respond to review feedback. Maintainers decide whether and when changes merge.

For readers new to GitHub, you can make a documentation edit using GitHub's web interface on your fork; a Pull Request can be created from that branch without local development tools.

### Try the Python demo (optional)

The simple change-impact example is available on `main` under `examples/change-impact-demo/`. From the repository root, with a working Python 3 installation:

```bash
python -m unittest discover -s examples/change-impact-demo/tests -p 'test_change_impact.py' -v
```





### Contribution rights and review

By submitting material, you confirm you have the right to contribute it under this repository's Apache-2.0 license; include attribution for third-party material where required. Do not include confidential, customer, controlled or private-laboratory material.

A DCO `Signed-off-by` policy is **not currently required**. If the maintainers decide to introduce one, the policy and instructions must first be documented and communicated.

CI test success is not engineering approval, qualification or certification. Human review is required for decisions and merges.

## Your first 30–90 minutes

1. Pick an unassigned [good first issue](https://github.com/HAKOSARI/sakarya-aerospace--engineering-showcase/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22). Comment with your proposed scope before starting.
2. Fork the repository, create a topic branch, and make **one** small, reviewable change.
3. For Python changes, run `python -m pytest -q tests/test_camera_evidence.py tests/test_scope_evidence.py` from `examples/change-impact-demo`. For documentation changes, check links and explain what you changed.
4. Open a PR describing **problem, change, test evidence, and limitations**. A maintainer will review; review timing is not guaranteed.

### Suggested 30-minute workshop

- **0–5 min:** Read the public README Quick Start and distinguish synthetic software evidence from engineering acceptance.
- **5–10 min:** Choose a `good first issue` and fork the repository.
- **10–20 min:** Make one small documentation improvement or add a synthetic test.
- **20–27 min:** Run applicable checks and open a PR with the exact commands and results.
- **27–30 min:** Review the PR description and identify follow-up questions. Maintainer approval is required for merge.

The workshop is optional and is not a promise of employment, internship, academic credit or endorsement.

The R1–R7 camera implementation from [PR #2](https://github.com/HAKOSARI/sakarya-aerospace--engineering-showcase/pull/2) is already included on `main` through the integration history; it is not an unmerged draft dependency. Use the current `main` files and tests as the reference baseline.

### Suggested starter tasks

- **30 min:** Improve one confusing R1–R7 term in the README; link to the reference code and explain why.
- **45–60 min:** Add a synthetic boundary-case assertion (e.g. scope, future date) without weakening existing tests.
- **60–90 min:** Improve keyboard accessibility or explanatory copy in the no-install browser demo.

Never paste private laboratory files, real customer datasets, export-controlled material, API tokens, or personal data into public issues or PRs. Contributions are voluntary; no reward, internship, employment, or merge acceptance is promised.
