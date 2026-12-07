# P0 audit

Status: DRAFT, compiled 2026-12-07 under protocol tag p0-protocol-v1-amend1. This file
compiles facts already recorded in the repository; it adds no new analysis. Every
statement cites its source; missing information is marked "not found".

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

Sources: docs/p0_schema_selection.json and docs/p0_schema_inspection.json (both in the
working tree, not yet committed at the time of this draft).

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

## Open items carried forward

- Edge direction: edges for Step 4 come from <request_type>_ms_rpc_map.csv with
  provenance "dataset-provided, direction unverified"; if direction cannot be shown,
  Step 4 is blocked (docs/PROTOCOL.md section 2; docs/STATE.md, Risks).
- Synthetic calibration: generators, frozen thresholds and the 200-run pass criterion
  (>= 95% correct separately for known-inclusive and known-exclusive truth) are
  pending; until it passes, real-data access is limited by docs/PROTOCOL.md section 8.1
  (docs/PROTOCOL.md section 8; docs/STATE.md, "Inputs for next step").
- RCAEval feasibility (Step 6): not found. The repository defines no Step 6 and does
  not mention RCAEval (searched docs/, README.md and CLAUDE.md). docs/PROTOCOL.md
  section 1.1 defines Steps 1-5 only; "Step 7" appears only in docs/STATE.md, as the
  step at which this file is to be written.
