# STATE

Date: 2026-12-08
Phase: P0 closed (STOP RULE outcome of Amendment 3); P1 not started.

Done:
- Bootstrap: commit 4d17c8c, annotated tag p0-bootstrap (tag object
  b5a20bc163c4d473c80f8f12bd3ab6e52173a12c).
- CLAUDE.md added: commit 91d6416.
- P0 Step 1 (source check on the meaning of the latency column): done. What the
  repository records about it is compiled in docs/p0_audit.md (sources checked: not
  found; verdict: not established).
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
- P0 audit code: src/audit/ tests (a)-(d) and the section 7 verdict rule, commit 8d183d5.
- Synthetic calibration config frozen: commit 616392f4220c22e3b7a162c7b0a5cea86b5f4122;
  generators and runner: commit 860eec0.
- 2026-12-08: Synthetic calibration run (200 runs): FAILED. Correct-verdict rate 0.860
  for inclusive truth and 0.715 for exclusive truth (both must be >= 0.95).
  Results: results/p0_calibration/calibration.json (commit 2c1dce9); facts in
  docs/p0_audit.md.
- Amendment 3 (dataset-level verdict): commit 304d12c04f88646930eb8e56dc2bd0ce9f518af8,
  tag object 3e7affe7d8ee7699789fc3abeea4351c198d011a (p0-protocol-v1-amend3), pushed
  2026-12-08.
- Recalibration config frozen: commit 707e3628d90a5539cf823f5a7405d7c8aa0376cb; dataset
  rule: commit c6b1aef.
- 2026-12-08: One-shot recalibration (200 runs): FAILED. Run-level correct rate
  inclusive 1.00, exclusive 0.91 (needs >= 0.95); wrong-direction runs 0 and 0.
  Results: results/p0_calibration/recalibration.json (commit 4de70f2).
- Step 5 call graphs: docs/p0_graphs.json (commit a84179c); all rows mapped (compose
  30 nodes, home 7, user 9); Gate 2 passed under assumptions A0-A2.
- Step 6 RCAEval desk review: docs/p0_rcaeval.md (commit f52f87f); ruled out as primary
  dataset on documented evidence.
- Step 4 on real data: not run (STOP RULE outcome).
- Step 7: docs/p0_audit.md final; commit "p0: close P0 audit", annotated tag p0-audit-v1
  (SHAs: see "git ls-remote --tags origin"; a tag cannot record its own SHA here).

Tags (tag object -> commit):
- p0-bootstrap b5a20bc163c4d473c80f8f12bd3ab6e52173a12c -> 4d17c8cafae2a1d56025bf02826ac29424227d16
- p0-protocol-v1 a45d9da8fab61a4467a3c0750f2a4b6a666549c0 -> ec6bc96ab8877c46b00dacee60406477ee81226e
- p0-protocol-v1-amend1 e9b6ba8406bcc6ad0f60ed109b4947c729f74e53 -> f456803f2883eb2ddbba083f178cc502292f71eb
- p0-protocol-v1-amend2 61dc273dc3a6bf1bb9a57d32497a72f61a3636a1 -> 2bbd296b626aab53bbc46aacade79161b9e570a7
- p0-protocol-v1-amend3 3e7affe7d8ee7699789fc3abeea4351c198d011a -> 304d12c04f88646930eb8e56dc2bd0ce9f518af8
- p0-audit-v1 -> the "p0: close P0 audit" commit

Protocol status: FROZEN at annotated tag p0-protocol-v1 (commit
ec6bc96ab8877c46b00dacee60406477ee81226e, tag object
a45d9da8fab61a4467a3c0750f2a4b6a666549c0, pushed 2026-12-03). From that tag on, only
appended, tagged amendments.

Open decisions:
- Licence (undecided).
- Repository visibility (private for now).
- P1 design: how to carry both latency semantics (inclusive and exclusive) through the
  analysis.
- Whether to contact the dataset authors for the definition of latency_i, and who does it.
- Whether to treat the asynchronous compose-post -> write-home-timeline edge as a tree
  edge in P1.
- RCAEval: only if a sample case shows parent span ids (needs a download > 50 MB).

Risks:
- Meaning of the latency column (inclusive vs exclusive): unknown at P0 close
  (docs/p0_audit.md, Step 4 STOP RULE outcome).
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
- 2026-12-08: Synthetic calibration failed its pass criterion. Under the frozen
  protocol, real-data access stays limited by PROTOCOL 8.1 and Step 4 cannot run.

- 2026-12-08: User decision (option 1): Amendment 3 makes one dataset-level verdict
  the primary estimand, written after the failed calibration; it is tested by a
  one-shot 200-run recalibration. If that fails, P0 closes with the STOP RULE outcome.

- 2026-12-08: Recalibration under Amendment 3 failed (exclusive run-level 0.91); P0
  closes with the STOP RULE outcome; no further rule or threshold change in P0.
- 2026-12-08: Step 5 placement of duplicate rows relies on inferred assumptions A1
  (breadth-first row order) and A2 (one child row per (operation, node) per parent).
- 2026-12-08: Compose node count 30 vs 28 in the GAMMA paper: unexplained.
- 2026-12-08: Request-rate column (test (d)): unknown; Step 4 was not run.
- 2026-12-08: Older commit 0b589e7 carries commit trailers; not rewritten (would need a
  force push).

Inputs for P1 (exact):
- Protocol: docs/PROTOCOL.md at tag p0-protocol-v1-amend3; P0 outcome in
  docs/p0_audit.md at tag p0-audit-v1.
- Data scope: 556 processed_dataset CSV files (compose 188, home 184, user 184),
  docs/p0_file_inventory.json; Kaggle dataset
  gagansomashekar/microservices-bottleneck-detection-dataset (version not recorded).
- Graphs: docs/p0_graphs.json (latency_i -> node, parent -> child edges per request
  type; assumptions A0-A2) built from docs/p0_dsb_edges.json and the rpc_map files
  (SHA-256 in its provenance).
- Schema facts: docs/p0_schema_inspection.json (compose 213 columns, home 52, user 66
  in the 8-file sample; per node: latency, start, 4 container metrics, label_RPC).
- Semantics: unknown; carry inclusive and exclusive readings as alternatives.
- Audit code: src/audit/ (tests (a)-(d), node and dataset verdict rules), synthetic
  results in results/p0_calibration/ (calibration.json, runs.json, recalibration.json).
- RCAEval: ruled out as primary (docs/p0_rcaeval.md).

Post-P0 provenance fix (2026-12-08, after p0-audit-v1; the tag is not moved):
- PROTOCOL_TAG in src/audit/__init__.py was still "p0-protocol-v1-amend2" when the
  Amendment 3 recalibration ran. The results files record: recalibration.json
  protocol_tag "p0-protocol-v1-amend3" (set explicitly by the runner after the
  provenance call), calibration.json protocol_tag "p0-protocol-v1-amend2" (the current
  tag when it ran). Both results files are left unchanged.
- Constant set to "p0-protocol-v1-amend3": commit 4c444d5.
- docs/p0_graphs.json at p0-audit-v1 carried a hand-set protocol_tag (amend3) and
  git_dirty true; it was regenerated from the clean commit 4c444d5 in commit 409b8e1.
  Only git_sha, git_dirty and timestamp_utc changed. The field git_dirty_note in that
  file still states that the tree was dirty; it is stale text from the script and is
  superseded by git_dirty false.
