# P0 audit

Status: FINAL, closed 2026-12-08 under protocol tag p0-protocol-v1-amend3 with the
STOP RULE outcome of Amendment 3 (section "Step 4" below). Earlier sections were
compiled 2026-12-07 (amend1) and 2026-12-08 (amend2). This file compiles facts recorded
in the repository; numbers come only from the cited results/ and docs/ files. Missing
information is marked "not found" or "unknown". Wording is structural correlation only;
no causal claim is made.

## Step 1 - latency semantics

What the repository records (exact quotes):

- docs/STATE.md (added in commit ec6bc96ab8877c46b00dacee60406477ee81226e):
  "P0 Step 1 (source check on the meaning of the latency column): done. Findings are
  not in the repository yet; they will be written to docs/p0_audit.md at P0 Step 7."
- docs/STATE.md, Risks (added in commit ec6bc96ab8877c46b00dacee60406477ee81226e):
  "Meaning of the latency column (inclusive vs exclusive): not recorded in the
  repository until docs/p0_audit.md exists."
- docs/PROTOCOL.md section 1.1 (frozen at tag p0-protocol-v1, commit
  ec6bc96ab8877c46b00dacee60406477ee81226e): "L_p(t): latency value of node p in window
  t, as given in the data file. Whether it is inclusive or exclusive time is not
  established by the sources checked in P0 Step 1 (findings to be recorded in
  docs/p0_audit.md); tests (a)-(c) address it."

Not found:

- Which sources Step 1 checked, and what each source says: not found in the repository
  (searched all commit messages, docs/, results/, README.md and CLAUDE.md for "Step 1",
  "inclusive", "exclusive" and "latency semantics").
- A verdict (inclusive or exclusive): not found. The only recorded outcome is the
  PROTOCOL 1.1 sentence above: the checked sources do not establish it.

Status of the statistical tests: per docs/PROTOCOL.md section 1.1, tests (a)-(d) on real
data are P0 Step 4, not Step 1. They have not been run: no test result file exists
(results/ holds only .gitkeep and the git-ignored listing inventory
results/p0_audit/file_inventory.json). Per docs/PROTOCOL.md section 8.1, no test code
may be run on real data until the synthetic calibration meets its pass criterion.

## Step 3 - file inventory and schema

### File scope (Amendment 1)

- Source: docs/PROTOCOL.md, Amendment 1 (tag p0-protocol-v1-amend1, commit
  f456803f2883eb2ddbba083f178cc502292f71eb), citing the inventory tracked as
  docs/p0_file_inventory.json (commit eda8d84e12a19d1e4791cfe10812cb500e15b05a).
- P0 scope: 556 processed_dataset CSV files: compose 188, home 184, user 184
  (docs/PROTOCOL.md, Amendment 1).
- Each of the three directories also holds one rename.sh script, excluded from scope
  (docs/PROTOCOL.md, Amendment 1).
- No two of the 556 CSV files share a byte size; no duplicate CSV file is known
  (docs/PROTOCOL.md, Amendment 1).
- The inventory was built from a bounded Kaggle listing truncated before raw_dataset/
  (boundary page 3, zero-based index 163, 25 pages at page-size 200), timestamp
  2026-12-06T10:45:09Z (docs/p0_file_inventory.json, provenance).

### Classification by file name

Source: docs/p0_file_inventory.json, "counts_by_directory_and_class" and "rules". The
class comes from the base file name only (cpu_mem*, cpu_*, mem_*, net_*, else unknown).

| class    | compose | home | user | total |
|----------|--------:|-----:|-----:|------:|
| cpu_only |      79 |   75 |   75 |   229 |
| mem_only |      40 |   40 |   40 |   120 |
| net_only |      30 |   30 |   30 |    90 |
| cpu_mem  |      39 |   39 |   39 |   117 |
| unknown  |       1 |    1 |    1 |     3 |

- The 3 "unknown" entries in these directories are the rename.sh scripts; the 556 CSV
  files are all cpu_only, mem_only, net_only or cpu_mem (same table).
- The inventory also lists 4 meta-data CSV files, class unknown, outside the P0 file
  scope and handled under PROTOCOL section 2 (docs/p0_file_inventory.json;
  docs/PROTOCOL.md, Amendment 1).
- For the PROTOCOL 1.4 minimum, only cpu_only, mem_only and net_only count
  (docs/PROTOCOL.md, Amendment 1). The check of this name-based classification against
  labels is postponed until synthetic calibration passes (docs/PROTOCOL.md section 1.4).

### Schema-inspection sample

Sources: docs/p0_schema_selection.json and docs/p0_schema_inspection.json (commit
0b589e7).

- Selection (docs/p0_schema_selection.json): pools of CSV files with class cpu_only
  (229), mem_only (120) and net_only (90), compose/home/user pooled; names sorted;
  random.seed(0) once, then random.sample in the order cpu_only (k=3), mem_only (k=3),
  net_only (k=2); Python 3.14.0; built at commit eda8d84; no file content read.
- Inspection (docs/p0_schema_inspection.json): each file downloaded alone to a scratch
  directory outside the repository, read with pandas in chunks of 100000 rows, then
  deleted; only column names, pandas-inferred dtypes per chunk and row counts were
  recorded (PROTOCOL 8.1). pandas 3.1.2, Kaggle CLI 2.2.5; Kaggle dataset version
  "unknown (CLI downloads the current version; not recorded)".

| directory | file                                       | rows   | columns | dtypes consistent across chunks |
|-----------|--------------------------------------------|-------:|--------:|---------------------------------|
| user      | cpu_sept20_10min_800_8_graph_2.csv         |  59585 |      66 | yes |
| home      | cpu_aug30_25min_800_7_graph_2.csv          | 322270 |      52 | yes |
| user      | cpu_july31_25min_repeat_800_3_graph_2.csv  | 224771 |      66 | yes |
| user      | mem_sep25_10min_800_3_graph_2.csv          |  24023 |      66 | yes |
| home      | mem_sep25_10min_800_12_graph_2.csv         |  30850 |      52 | yes |
| compose   | mem_sep22_10min_800_5_graph_1.csv          |  17159 |     213 | yes |
| home      | net_oct4_10min_800_12_graph_2.csv          |  66571 |      52 | yes |
| user      | net_oct4_10min_800_14_graph_2.csv          |  49960 |      66 | yes |

- All 8 files matched their inventory byte size and were confirmed deleted after
  reading (docs/p0_schema_inspection.json, "size_matches_inventory",
  "download_and_delete_confirmed").
- One selected file carries the name flag possible_rerun (name contains "repeat"); the
  flag is a name flag only, with no conclusion about content
  (docs/p0_schema_selection.json; docs/p0_file_inventory.json, "rules").

### Open structural question (not a conclusion)

In this 8-file sample, every home file has 52 columns, every user file 66 and the single
compose file 213 (docs/p0_schema_inspection.json). Whether column counts or column names
are constant within a directory across all 556 files is unknown. This is carried to
Step 5 as an open question; no conclusion is drawn here.

## Step 3 - synthetic calibration (PROTOCOL section 8): FAILED

Outcome: the pass criterion is not met. Both pooled correct-verdict rates must be at
least 0.95; inclusive truth reached 0.860 and exclusive truth 0.715. Per PROTOCOL 8.1,
real-data access therefore stays limited to listings, names, sizes, column names,
dtypes and row counts, and no test runs on real data. No threshold was changed. The
user then chose option 1 (Amendment 3, next section).

Sources:
- Result file: results/p0_calibration/calibration.json (commit
  2c1dce9; per-run records in results/p0_calibration/runs.json). Provenance in the
  file: code commit 860eec0558b7f917739d7ab169addaf30bf49fdc, dirty false, UTC
  2026-12-08T10:53:20Z, protocol tag p0-protocol-v1-amend2, src/audit SHA-256
  81739870cdaa3d3ef09dd4c0636d434d9d3e83fb09e55bc4fc6efee840ec2275.
- Generator config: experiments/p0_calibration_config.json, frozen in commit
  616392f4220c22e3b7a162c7b0a5cea86b5f4122 before the run (the runner checks that the
  config is unchanged from that commit).
- Code: src/audit/ (tests (a)-(d), verdict rule; commit 8d183d5), src/audit/synth.py and
  experiments/run_p0_calibration.py (commit 860eec0).

Design (from the config): 200 runs, one truth type per run, 100 per truth type, a
factorial grid lambda {0, 0.15, 0.3, 0.45, 0.6} x cv {0.1, 0.2, 0.35, 0.5} x 5 reps;
random trees of 7-30 nodes (depth <= 4, fan-out <= 6, >= 4 non-leaf); 40-120 files per
run; 120-300 windows per file at 5 s (synthetic assumption); 1-3 single-node fault
events per file; rate column present in half of the runs; inclusive floor 0.3.
Audit settings G = 60 s, B = 2000, seed 0. Totals: 200 runs, 16449 files, 1781
non-leaf node-runs (906 inclusive, 875 exclusive).

Main results (calibration.json, "main"):

| quantity | inclusive truth | exclusive truth |
|---|---:|---:|
| correct-verdict rate (pass needs >= 0.95) | 0.860 (n = 906) | 0.715 (n = 875) |
| verdicts inclusive / exclusive / inconclusive | 779 / 0 / 127 | 1 / 626 / 248 |
| test (a) correct-supporting rate | 1.000 | 0.672 |
| test (b) correct-supporting rate | 0.753 | 0.914 |
| test (c) correct-supporting rate | 0.885 | 0.811 |
| test (b) testability rate | 0.928 | 0.919 |

- Test (c) labels known-exclusive nodes inclusive at rate 0.085 (74 of 875).
- Test (a) is inclusive-supporting for 189 of 875 exclusive-truth node-runs.
- Test (c) is exclusive-supporting for 98 of 906 inclusive-truth node-runs; test (b)
  is exclusive-supporting for 25 and inconclusive for 196 (134 inconclusive, 62
  insufficient units) of them.
- Most frequent decision patterns among incorrect node-runs (results/p0_calibration/
  runs.json): inclusive truth (a, b, c) = (inclusive, inclusive, exclusive) 82 times
  and (inclusive, exclusive, inclusive) 25 times; exclusive truth (inclusive,
  exclusive, exclusive) 139 times, (exclusive, exclusive, inclusive) 30 times.
- STOP-rule checks per run: (b) testable for < 50% of non-leaf nodes in 0 of 200 runs;
  > 50% of non-leaf verdicts inconclusive in 17 of 200 runs (rate 0.085).
- Multiplier floor (0.05) applied to at most 3.35% of values in any run (mean 0.79%).

Exploratory breakdowns of the correct-verdict rate (calibration.json,
"breakdowns_exploratory"; exploratory, outside the pass criterion):

| breakdown | level | inclusive | exclusive |
|---|---|---:|---:|
| lambda | 0.0 / 0.15 / 0.3 / 0.45 / 0.6 | 0.785 / 0.849 / 0.904 / 0.902 / 0.869 | 0.818 / 0.775 / 0.712 / 0.650 / 0.618 |
| cv | 0.1 / 0.2 / 0.35 / 0.5 | 0.657 / 0.911 / 0.950 / 0.924 | 0.655 / 0.638 / 0.732 / 0.847 |
| rate column | absent / present | 0.868 / 0.851 | 0.654 / 0.772 |
| composition mode | parallel / serial | 0.966 / 0.760 | 0.722 / 0.709 |
| children contribution ratio | [0.3,0.5) / [0.5,1) / [1,2) / [2,5) / [5,inf) | 0.667 / 0.859 / 0.885 / 0.907 / 0.840 | 0.035 / 0.423 / 0.791 / 0.806 / 0.848 |
| parent/children own-time ratio | [0,0.25) / [0.25,0.5) / [0.5,1) / [1,2) / [2,4) / [4,inf) | 0.852 / 0.888 / 0.871 / 0.881 / 0.737 / 0.800 | 0.962 / 0.859 / 0.784 / 0.450 / 0.042 / 0.000 |

Pre-declared sensitivities (exploratory, outside the pass criterion; 40 runs each;
calibration.json, "sensitivities_exploratory"), correct-verdict rate inclusive /
exclusive: floor 0.1: 0.826 / 0.673; floor 0.5: 0.886 / 0.667; E_n sigma 0.4: 0.814 /
0.787; E_n sigma 1.0: 0.851 / 0.690.

Implementation choices recorded for review (src/audit/):
- z baseline SD uses ddof = 1; fewer than 2 normal windows makes the SD undefined.
- Test (b) bootstrap resamples the files that contribute at least one usable unit of p.
- Test (c) regresses on within-file demeaned normal windows without an intercept (the
  demeaned intercept is zero); the unadjusted reduced model then has R2 = 0.
- Test (c) treats the case where both decision conditions hold as inconclusive.
- In calibration, test (d) is "yes" exactly when the synthetic rate column is present
  (known by construction, per the config).

## Amendment 3 - one-shot recalibration of the dataset-level verdict: FAILED

Amendment 3 (tag p0-protocol-v1-amend3, commit
304d12c04f88646930eb8e56dc2bd0ce9f518af8) was written after the failed calibration. It
makes the primary P0 estimand a single dataset-level verdict pooled over decisive
per-node verdicts. With k the number of decisive verdicts and s the inclusive share
among them, the verdict is inclusive if k >= 3 and s >= 0.8, exclusive if k >= 3 and
s <= 0.2, and inconclusive otherwise. The pass criterion has two parts: a run-level
correct rate >= 0.95 for each truth type, and at most 1 wrong-direction run per truth
type. The recalibration ran once.

Sources:
- Result file: results/p0_calibration/recalibration.json (commit 4de70f2).
  Provenance: code commit c6b1aef52ed9a72cb30369e1441466c052cfe364, dirty false, UTC
  2026-12-08T11:27:33Z, protocol tag p0-protocol-v1-amend3, src/audit SHA-256
  88799230c78682c8b5eea74c0b2c8e419fe95029304afb9b88fd29edfbc8c6bc.
- Config: experiments/p0_recalibration_config.json, frozen in commit
  707e3628d90a5539cf823f5a7405d7c8aa0376cb before the run. Generator settings are as in
  616392f, and the seed family is [1, run_index].
- Dataset rule: src/audit/verdict.py dataset_verdict, commit c6b1aef, with hand-computed
  tests in tests/test_audit.py.

Run-level results (recalibration.json, "run_level"; "passed": false):

| quantity | inclusive truth | exclusive truth |
|---|---:|---:|
| run-level correct rate (pass needs >= 0.95) | 1.00 (100 of 100) | 0.91 (91 of 100) |
| run verdicts inclusive / exclusive / inconclusive | 100 / 0 / 0 | 0 / 91 / 9 |
| wrong-direction runs (pass needs <= 1) | 0 | 0 |
| k: min / p25 / median / p75 / max | 3 / 5 / 7 / 10 / 14 | 1 / 4 / 6 / 8 / 13 |
| runs with k < 3 | 0 | 8 |
| s: min / median / max | 1.0 / 1.0 / 1.0 | 0.0 / 0.0 / 0.25 |
| runs with s >= 0.8 / s <= 0.2 / in between | 100 / 0 / 0 | 0 / 99 / 1 |

- The 9 inconclusive exclusive-truth runs (results/p0_calibration/recalibration.json,
  "runs") break down as follows:
  - Runs 45, 159, 163, 167, 171, 177, 187 and 195 have k < 3 (k = 1 or 2, all decisive
    verdicts exclusive).
  - Run 175 has k = 4 and s = 0.25 (1 inclusive, 3 exclusive).
- The exclusive criterion failed because there were too few decisive per-node verdicts
  or a single wrong-direction node. No run reached a wrong-direction dataset verdict.

Per-node rates for comparison (exploratory; recalibration.json,
"per_node_exploratory"):
- Correct-verdict rate: inclusive 0.846 (n = 895), exclusive 0.718 (n = 866).
- Test (b) testability: 0.916 (n = 1761).
- Test (c) exclusive-supporting rate on inclusive-truth node-runs: 108 of 895.
- Test (c) inclusive-supporting rate on exclusive-truth node-runs: 76 of 866.

## Step 5 - per-request-type call graphs

Source: docs/p0_graphs.json (commit a84179c), built by experiments/p0_step5_graphs.py.
Inputs:
- The three meta-data rpc_map files, downloaded again 2026-12-08 to a scratch folder
  outside the repository and deleted after use. Their SHA-256 values are in the file's
  provenance.
- docs/p0_dsb_edges.json (Amendment 2).

| request type | rpc_map rows | rows merged into latency_0 | nodes reached | rows not mapped | latency columns in schema sample |
|---|---:|---|---:|---:|---|
| compose | 32 | 0, 1, 2 (nginx-thrift) | 30 | 0 | 0-29 |
| home | 9 | 0, 1, 2 (nginx-thrift) | 7 | 0 | 0-6 |
| user | 11 | 0, 1, 2 (nginx-thrift) | 9 | 0 | 0-8 |

The schema-sample column is from docs/p0_schema_inspection.json. Gate 2 passed: every
row maps to a parent with a code call site, a datastore host key or an nginx entry
edge. Compose has 30 nodes, against 28 in the GAMMA paper; the explanation is not
found.

Assumptions:
- Row 6, user-service_UploadUserWithUserId, maps to the nginx entry
  UploadCreatorWithUserId. The method name mismatch is recorded in the file and
  unexplained.
- The compose-post -> write-home-timeline edge is an asynchronous RabbitMQ
  publish/consume.
- A0, the root merge, is documented on the dataset page.
- A1 (breadth-first row order) and A2 (one child row per (operation, node) per parent)
  are inferred, not documented. They are needed only to place the 9 duplicate
  compose-post-redis rows and the post-storage / user-timeline / write-home-timeline
  children under one of several compose-post-service rows (docs/p0_graphs.json,
  "assumptions_used"). Under these assumptions, depth never decreases in row order.

## Step 4 - real-data verdict: not run (STOP RULE outcome)

No test ran on real data. The section 8 calibration failed
(results/p0_calibration/calibration.json), and so did the Amendment 3 recalibration
(results/p0_calibration/recalibration.json). Under Amendment 3, P0 therefore closes with
the STOP RULE outcome:

- Latency semantics of latency_i: unknown.
- P1 carries both semantics (inclusive and exclusive) as alternative hypotheses.
- Additional measurement: ask the dataset authors for the definition of latency_i.

Under Amendment 3, no further rule or threshold change is made in P0. Real-data access
stays limited by PROTOCOL section 8.1, and no Step 4 verdict table exists.

## Request-rate column (test (d))

Unknown. The column-name keyword search (test (d)) on real data belongs to Step 4, which
was not run. No test (d) result is recorded for the 8-file schema sample
(docs/p0_schema_inspection.json records column names only).

## RCAEval (Step 6)

Ruled out as a P0/P1 primary dataset on the documented evidence (docs/p0_rcaeval.md,
commit f52f87f):
- RE1 has metrics only.
- For RE2 and RE3, no parent span id or call graph was found in the paper, README or
  Zenodo record.
- Archives with traces are 190.8 MB to 2.8 GB.

It could become an option only if a sample case confirms parent span ids and
per-service latency columns. That would be a P1 decision.

## Consequence for P1

P1 cannot assume either latency semantics. Each analysis that depends on how a parent's
latency_i relates to its children must therefore be run, or bounded, under both the
inclusive and the exclusive reading, and results must be reported per reading.

The call trees in docs/p0_graphs.json give a node and edge set for each request type.
Their placement of duplicate rows relies on the inferred assumptions A1/A2, and their
provenance is source-code-derived, with version identity with the dataset unconfirmed.

The synthetic results show that the dataset-level rule never gave a wrong-direction
verdict in 200 runs, but it was inconclusive in 9 of 100 exclusive-truth runs, mostly
when fewer than 3 per-node verdicts were decisive. Any later real-data use of the rule
would need a new pre-registration.

The cheapest step to resolve the semantics is to ask the dataset authors for the
definition of latency_i.
