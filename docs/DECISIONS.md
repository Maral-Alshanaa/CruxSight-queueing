# DECISIONS

- 2026-12-02: Repository is private until further decision; default branch is main.
- 2026-12-02: Licence is undecided; no LICENSE file for now.
- 2026-12-02: CST-GNN repository (CruxSight.ai) is a read-only reference and is never modified.
- 2026-12-02: Reporting language is structural correlation / estimation, not causal inference.
- 2026-12-03: Test (b) null is Delta_z = 0; 0.5 is a practical margin, not the null.
- 2026-12-03: Test (c) uses an asymmetric rule (point estimate DeltaR2 for inclusive, CI bound for exclusive), checked by synthetic calibration.
- 2026-12-03: Post-fault guard G = 60 s for tests (a) and (c); G = 0 is exploratory only.
- 2026-12-03: Provisional Step 4 edge source: dataset-provided <request_type>_ms_rpc_map.csv, direction unverified until Step 5.
- 2026-12-03: Native Windows workflow: tests run with "py -m pytest -q"; make is not required.
- 2026-12-03: Test (b) verdict is attached to the ancestor node p, not to the faulted node.
- 2026-12-03: Test (b) low-N guard counts units: >= 5 units from >= 3 distinct files per node.
- 2026-12-03: Post-fault guard G also applies to the normal windows used as the test (b) z baseline.
- 2026-12-03: Synthetic generator config is committed before the 200-run calibration; results store that SHA.
- 2026-12-03: Until synthetic calibration passes, real files may be inspected only for listings, names, sizes, column names, dtypes and row counts; no latency/label statistics or test code on real data.
- 2026-12-03: Step 3 records only the source (file names) of the cpu/mem/net classification; the check against labels waits until calibration passes and precedes any Step 4 test.
- 2026-12-03: Exception to the data-access rule: <request_type>_ms_rpc_map.csv may be read in full once its column names are shown to hold no latency or label columns; otherwise Step 4 is blocked.
- 2026-12-03: Calibration pass criterion: correct-verdict rate pooled over (non-leaf node x run), >= 95% separately for known-inclusive and known-exclusive truth; leaves excluded.
- 2026-12-03: Protocol v1 approved by the user and frozen (commit 'p0: freeze protocol v1', annotated tag p0-protocol-v1).
