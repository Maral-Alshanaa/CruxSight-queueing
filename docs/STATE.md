# STATE

Date: 2026-12-03
Phase: P0 in progress.

Done:
- Bootstrap: commit 4d17c8c, annotated tag p0-bootstrap (tag object
  b5a20bc163c4d473c80f8f12bd3ab6e52173a12c).
- CLAUDE.md added: commit 91d6416.
- P0 Step 1 (source check on the meaning of the latency column): done. Findings are not
  in the repository yet; they will be written to docs/p0_audit.md at P0 Step 7.
- P0 Step 2 (test plan, docs/PROTOCOL.md): approved by the user 2026-12-03;
  committed in the freeze commit ec6bc96 "p0: freeze protocol v1".
- Amendment 1: commit f456803f2883eb2ddbba083f178cc502292f71eb, tag object
  e9b6ba8406bcc6ad0f60ed109b4947c729f74e53, pushed 2026-12-06.
- docs/p0_file_inventory.json is the tracked copy of the inventory Amendment 1 cites
  (results/p0_audit/file_inventory.json, git-ignored), built while HEAD was at commit
  9235495 (before the amendment commit and tag).

Protocol status: FROZEN at annotated tag p0-protocol-v1 (commit
ec6bc96ab8877c46b00dacee60406477ee81226e, tag object
a45d9da8fab61a4467a3c0750f2a4b6a666549c0, pushed 2026-12-03). From that tag on, only
appended, tagged amendments.

Open decisions:
- Licence (undecided).
- Repository visibility (private for now).

Risks:
- Meaning of the latency column (inclusive vs exclusive): not recorded in the repository
  until docs/p0_audit.md exists.
- Edge direction in <request_type>_ms_rpc_map.csv: unverified; Step 4 is blocked if not shown.
- Too few units (>= 5 from >= 3 files per node) may make test (b) untestable
  (STOP RULE, PROTOCOL 4.1).
- File time resolution may not express G = 60 s (STOP and ask, PROTOCOL 1.3).
- Fewer than 8 files (3 cpu, 3 mem, 2 net) makes all verdicts exploratory.
- File naming convention (cpu / mem / net classification): unknown until Step 3; Step 3
  records only its source, and the check against labels waits until calibration passes
  (PROTOCOL 1.4, 8.1).
- Request-rate column availability: unknown (test (d)).
- Dataset location: not found in the repository.
- 2026-12-04: Kaggle file listing did not reach a verified end (repeated page tokens,
  more than 1800 entries seen); no inventory was accepted. Step 3c is open.
- 2026-12-06: Correction to the above: the bounded 25-page re-run showed no repeated
  page tokens; the crawl had simply not reached the end of a larger-than-expected
  dataset (raw_dataset/ added thousands of entries beyond processed_dataset/). See
  Amendment 1 for the confirmed file scope.

Inputs for next step:
- P0 scope is now confirmed (556 CSV files, compose/home/user, Amendment 1). Next is
  Step 3d/3e: file selection for schema inspection under PROTOCOL 8.1, reading data
  with streaming/chunked access rather than full local download, given memory
  constraints; then synthetic calibration (section 8). Generator config is committed
  before the 200-run calibration (PROTOCOL section 8). Thresholds are used as frozen at
  p0-protocol-v1. Until calibration passes, real data access is limited by PROTOCOL 8.1
  (rpc_map files: column names listed first).
