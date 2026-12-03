# CruxSight-queueing

Interpretable queueing-model approach to root-cause / bottleneck localization in microservices.

Status: P0 (bootstrap and data audit). Nothing here is a result yet.

Core hypothesis (to be tested, not assumed): queueing-derived estimates improve localization
over exclusive-time z-score baselines, especially across systems and in few-shot settings.

Wording note: this project reports structural correlation and estimation, not causal inference.

## Layout

- docs/: SPEC.md, PROTOCOL.md, STATE.md, DECISIONS.md
- src/: library code
- tests/: unit tests
- experiments/: run scripts
- results/: per-run JSON and summaries only (no raw data, no weights over 5 MB)
- notebooks/: thin wrappers that call src/ only

## Licence

Undecided. No LICENSE file is present on purpose; until one is added, all rights are reserved.

## Reference

Previous approach (CST-GNN, github.com/Maral-Alshanaa/CruxSight.ai) is a read-only reference.

## Development

    make test
