# PROTOCOL

Stub (P0). No thresholds, tests or stop rules are frozen yet.

Rules:
- Pre-registration (thresholds, tests, stop rules) is committed and tagged BEFORE any real run.
- Amendments are appended, never edited, and tagged.
- Statistical unit: bootstrap over cases/files unless a phase says otherwise.
- Non-significant results are reported as "no detectable difference".
- Exploratory analyses are labelled exploratory.
- Every result file stores: git SHA, config, seed, data fingerprint, timestamp.
