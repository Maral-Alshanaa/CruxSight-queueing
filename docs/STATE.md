# STATE

Date: 2026-12-08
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
- Step 3d/3e schema selection and inspection (8 files, no statistics) and the draft
  docs/p0_audit.md: commit 0b589e7.
- Amendment 2: commit 2bbd296b626aab53bbc46aacade79161b9e570a7, tag object
  61dc273dc3a6bf1bb9a57d32497a72f61a3636a1 (p0-protocol-v1-amend2), pushed 2026-12-08.
- 2026-12-08: Edge source found in DeathStarBench source (Amendment 2). The nine
  rpc_map strings coexist in socialNetwork/src from c3d3b3a (2019-05-14) through
  44f7fbc (2021-03-16), reference commit bb2c8c1; all
  rpc_map node names found; 27 of 30 RPC suffixes in src, the other 3 are nginx
  locations. Edge lists at c3d3b3a and bb2c8c1 are identical apart from line numbers.
  Evidence: docs/p0_dsb_edges.json (regex over source, not a compiler parse).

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
- 2026-12-08: The rpc_map files hold no edge information (no caller/callee column);
  the edge-direction risk above is replaced by the open items below (Amendment 2).
- 2026-12-08: Not established: that the dataset was recorded on DeathStarBench
  c3d3b3a..44f7fbc; compose node count (28 in the GAMMA paper vs 30 in the rpc_map
  after merging its first 3 rows); the mapping of rpc_map rows to call-tree positions;
  UploadUserWithUserId (rpc_map) vs UploadCreatorWithUserId (Lua), unexplained.
- 2026-12-08: Edges are code-level call sites, not per-request invocations; the
  compose-post -> write-home-timeline edge is an asynchronous RabbitMQ publish (P1
  decision). If Step 5 cannot map rpc_map rows onto the graph consistently, Step 4
  stays blocked (STOP RULE).

Inputs for next step:
- Amendment 2 is committed and tagged (p0-protocol-v1-amend2, commit 2bbd296, pushed
  2026-12-08). Step 4 stays blocked under it until calibration passes and the Step 5
  mapping succeeds.
- Next input: Step 5 row-to-tree mapping, i.e. map each rpc_map row (compose 32, home 9,
  user 11 lines) onto a position in the per-request-type graph built from
  docs/p0_dsb_edges.json.
- Synthetic calibration (PROTOCOL section 8) is still pending. Generator config is
  committed before the 200-run calibration. Thresholds are used as frozen at
  p0-protocol-v1. Until calibration passes, real data access is limited by PROTOCOL 8.1.
