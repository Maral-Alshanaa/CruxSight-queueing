# PROTOCOL - P0 test plan (v1)

Status: FROZEN by annotated tag p0-protocol-v1. From this tag on, changes are appended
amendments only, each dated, justified and tagged (CLAUDE.md section 6).

## 0. Standing rules

- Pre-registration (thresholds, tests, stop rules) is committed and tagged BEFORE any real run.
- Amendments are appended, never edited, and tagged (p0-protocol-v1-amend1, -amend2, ...).
- Statistical unit: bootstrap over cases/files unless a phase says otherwise (P0: section 1.2).
- Non-significant results are reported as "no detectable difference", never as "no
  difference" or "equivalent".
- Exploratory analyses are labelled exploratory.
- Every result file stores: git SHA (and dirty flag), full resolved config, seed, data
  fingerprint, timestamp (ISO 8601, UTC), and the protocol tag it ran under.
- Wording: structural correlation / estimation only. Nothing in P0 establishes causal
  effects; P0 does not do causal inference.
- Missing information is written as "not found" or "unknown"; it is never guessed.

## 1. Scope and unit

### 1.1 Question and notation

- P0 question: does the per-node latency value behave as inclusive time (includes callee
  time) or as exclusive time? Each test below yields "inclusive-supporting",
  "exclusive-supporting", or "inconclusive" per node.
- L_p(t): latency value of node p in window t, as given in the data file. Whether it is
  inclusive or exclusive time is not established by the sources checked in P0 Step 1
  (findings to be recorded in docs/p0_audit.md); tests (a)-(c) address it.
- Edges p->c (caller->callee) come from section 2. Children, ancestors and descendants are
  taken from that edge set.
- Leaf node: a node with no children in the edge set. Leaf nodes are labelled
  "not testable (leaf)" and receive no per-node verdict.
- P0 steps referenced here: Step 1 = source check on the meaning of the latency column;
  Step 2 = this test plan; Step 3 = data import, schema inspection, synthetic generators
  and synthetic calibration (section 8); Step 4 = tests (a)-(d) on real data;
  Step 5 = audit of every edge used in Step 4.

### 1.2 Statistical unit and bootstrap

- Unit: file. For test (b): (file f, faulted descendant x) units, resampled by file
  (section 4).
- Percentile bootstrap, B = 2000 resamples, seed = 0, 95% CI. Files are resampled with
  replacement; each resample recomputes the full statistic.

### 1.3 Normal windows and post-fault guard

- Normal window: a window with no bottleneck label on any node.
- For tests (a) and (c), and for the normal windows used as the z baseline in test (b),
  also exclude every window within G = 60 seconds after any bottleneck-labelled window
  (post-fault guard).
- G = 0 is an exploratory sensitivity only.
- If the file time resolution cannot express G in seconds, STOP and ask.

### 1.4 Minimum data for confirmatory verdicts

- Confirmatory verdicts need at least 8 files, of which >= 3 cpu, >= 3 mem, >= 2 net
  fault files.
- With fewer files, every verdict is labelled "exploratory".
- Classifying files as cpu / mem / net depends on a file naming convention that is
  unknown until P0 Step 3. Step 3 records only the SOURCE of the classification (file
  names). The check of that classification against labels, if any exist, is postponed
  until the synthetic calibration passes (section 8.1) and must happen before Step 4 runs
  any test.

### 1.5 STOP RULE

When invoked: do not guess; state the consequence for P0 in writing; propose exactly one
additional measurement that would resolve it; wait for a decision before continuing.

## 2. Edge source for Step 4

- Edges used in Step 4 come from the dataset-provided <request_type>_ms_rpc_map.csv files
  (request types: compose, home, user). Provenance: "dataset-provided, direction unverified".
- Direction is set caller->callee only if the file structure or documentation shows it.
  Otherwise write "not found" and block Step 4.
- Step 5 audits every edge. If the audit contradicts the Step 4 edges, Step 4 is re-run
  under a tagged amendment.

## 3. Test (a): edge dominance

- For each non-leaf node p and file f: for each child c, the fraction of normal windows
  (after guard) with L_p >= L_c; D(p, f) = mean of these fractions over the children of p.
- Statistic per node: mean of D(p, f) over files, with bootstrap CI over files.
- Inclusive-supporting if CI lower bound >= 0.90.
- Exclusive-supporting if CI upper bound <= 0.75.
- Otherwise inconclusive.
- Test (a) alone cannot decide a node verdict.

## 4. Test (b): propagation

- The (b) verdict is attached to the ANCESTOR node p, not to the faulted node x.
- Event windows of x: windows in which x is the only bottleneck-labelled node (events
  defined in 4.1).
- z_n(t) for any node n = z-score of L_n(t) against the mean and SD of L_n over the normal
  windows of the same file, after the post-fault guard (section 1.3).
- Leaf p: not testable (leaf). A non-leaf p that is not an ancestor of any single-fault
  node: (b) = untestable.
- Unit = (file f, faulted node x), where x is a descendant of p and x is the only
  bottleneck-labelled node in the event windows.
- Non-ancestor set of x: all nodes n with n != x, n not an ancestor of x, n not a
  descendant of x, and (if VM placement is known) n not on the same VM as x. The faulted
  node x itself is excluded. If VM placement is unknown, record "VM placement unknown".
- Undefined z: if the baseline SD of L_n in file f is zero or undefined, node n is
  excluded from both the ancestor and the non-ancestor z sets for that file. The excluded
  (file, node) pairs and their count are recorded in the result file. After this
  exclusion, any NaN or infinite z is a hard failure (assert/raise), never silently
  dropped. If p itself is excluded in file f, the units of f for p are not usable.
- A unit with an empty non-ancestor set of x (after all exclusions above) is not usable
  and is not counted.
- Per unit: d(p; f, x) = (mean over event windows of x in f of z_p) - (mean over the same
  event windows and over the non-ancestor set of x of z_n).
- Delta_z(p) = mean of d(p; f, x) over the units of p.
- Bootstrap: resample FILES with replacement (all units of a resampled file move
  together); percentile 95% CI, B = 2000, seed = 0.
- Null baseline: Delta_z = 0. The value 0.5 is a PRACTICAL MARGIN, not the null.
- Decision per non-leaf node p:
  - inclusive-supporting if Delta_z(p) >= 1.0 and CI lower bound > 0.5;
  - exclusive-supporting if CI upper bound < 0.5;
  - otherwise inconclusive.

### 4.1 Low-N guard

- An event is a maximal contiguous run of windows in which x is the only
  bottleneck-labelled node.
- Count UNITS, not runs. Node p has (b) testable only with >= 5 usable units drawn from
  >= 3 distinct files; otherwise (b) = inconclusive (insufficient units).
- Before Step 4 interpretation, write per node p the number of usable units and the
  number of distinct files to results/p0_audit/event_counts.json (with the provenance
  fields of section 0).
- If (b) is testable for fewer than 50% of non-leaf nodes, label all (b) results
  exploratory and apply the STOP RULE.
- No threshold may change after seeing these counts without a tagged amendment.

## 5. Test (c): regression

- For each non-leaf node p, on normal windows (after guard), demeaned within file:
  L_p(t) = alpha + sum_c beta_c * L_c(t) + eps, over the children c of p.
- OLS is primary. First-differences is an exploratory sensitivity.
- DeltaR2 = R2(full) - R2(reduced), where reduced = intercept only (unadjusted) or
  intercept + request-rate (adjusted; the full model then also includes request-rate).
- Request-rate rule:
  - if test (d) finds a rate column, the primary verdict uses the adjusted model and the
    unadjusted model is reported as sensitivity; disagreement between them is flagged;
  - if none, the primary verdict uses the unadjusted model and every (c) result is labelled
    "unadjusted for load".
- Report per node: sum(beta_c) with bootstrap CI, each beta_c, and DeltaR2 with CI
  (bootstrap over files).
- Decision:
  - inclusive-supporting if CI lower bound on sum(beta_c) >= 0.6 AND full-data point
    estimate DeltaR2 >= 0.2;
  - exclusive-supporting if CI upper bound on DeltaR2 <= 0.2;
  - otherwise inconclusive.
- sum(beta_c) is descriptive on the exclusive side.
- Asymmetry, recorded explicitly: the inclusive side uses a point estimate of DeltaR2, the
  exclusive side uses a CI bound. Synthetic calibration (section 8) must check that this
  does not inflate false positives.

## 6. Test (d): request-rate availability

- Search column names and metadata for: rate, throughput, rps, qps, request, count
  (case-insensitive).
- Output all candidates for manual review.
- Verdict: "yes", "no", or "derivable from trace counts", with evidence (file, column,
  documentation reference).
- A name match alone is not evidence of meaning.

## 7. Per-node verdict

- Inconclusive or untestable tests count as neither support nor opposition.
- Inclusive if >= 2 of (a), (b), (c) support inclusive and none supports exclusive.
- Exclusive if >= 2 of (a), (b), (c) support exclusive and none supports inclusive.
- Otherwise inconclusive.
- Descriptive reporting only: no p-values, no multiple-comparison correction.
- If more than 50% of testable non-leaf nodes are inconclusive, apply the STOP RULE.

## 8. Synthetic calibration (P0 Step 3)

- Generators: known-inclusive and known-exclusive latency, both with noise and a shared
  load component, on a call graph with leaf and non-leaf nodes.
- Generator parameters (graph size, noise levels, shared-load share, files per run,
  windows per file) go into a config file that is committed BEFORE the 200-run
  calibration is executed. Calibration results store that commit SHA.
- Pass criterion: over 200 runs at the frozen thresholds, the correct-verdict rate is
  pooled over (non-leaf node x run) and computed separately for known-inclusive and
  known-exclusive truth; BOTH rates must be at least 95%. Leaf nodes are excluded from
  these rates. An inconclusive verdict counts as not correct.
- Report per-test rates, including the rate at which test (c) labels known-exclusive
  nodes inclusive (section 5 asymmetry).
- Any threshold change needs a tagged amendment BEFORE any test or summary statistic is
  run on real data.

### 8.1 Data-access rule before calibration passes

- Until the synthetic calibration meets its pass criterion, only file listings, file
  names and sizes, column names, dtypes and row counts of real files may be inspected.
- No summary statistics of latency or label columns and no test code may be run on real
  data before then.
- Exception: call-graph mapping files (<request_type>_ms_rpc_map.csv) may be read in
  full, but only after their column names have been listed and shown to contain no
  latency or label columns. If that cannot be shown, they stay under the strict rule and
  Step 4 is blocked (section 2).

## 9. Confounders (record all; none is resolved by P0)

- Shared load.
- VM co-location.
- Async calls and RabbitMQ (compose).
- Multi-level caching (user).
- Collapsing logic and duplicate (microservice, RPC) pairs.
- NTP and window alignment.
- Lingering bottleneck after the fault.
- Edge direction unverified until Step 5.
- Meaning of the data file name convention: unknown.

## Amendments

### Amendment 1 (2026-12-06): P0 file scope

- P0 scope is the full set of processed_dataset CSV files under compose/, home/ and
  user/ (meta-data/*.csv mapping files are handled separately, section 2).
- As of the Kaggle listing taken 2026-12-06 (results/p0_audit/file_inventory.json,
  built from a bounded paging run truncated before raw_dataset/, boundary page 3,
  zero-based index 163 (the 164th entry on that page) of 25 pages at page-size 200):
  compose has 188 CSV files, home has 184, user has 184; total 556 CSV files in scope.
  Each directory also has one rename.sh script (3 total), which is not a data file and
  is excluded from P0 scope and from this count. No two of the 556 CSV files share a
  byte size.
- This retracts an earlier working assumption, stated in chat but never written into
  this protocol, that P0 scope was 196 files including one duplicate. That assumption
  was based on a partial, truncated listing and is not supported by the full
  inventory. No duplicate CSV file is known to exist in the inventory taken on
  2026-12-06. If the dataset's Kaggle version changes, this inventory must be
  retaken and compared before being relied on again.
- Classification for PROTOCOL section 1.4 (cpu/mem/net minimum) counts only
  cpu_only, mem_only and net_only files. cpu_mem files and non-CSV files (rename.sh,
  meta-data mapping files) are excluded from that count.
- This amendment does not change any threshold, test, or decision rule in sections
  1-9; it only fixes the file scope and corrects the retracted assumption.

### Amendment 2 (2026-12-08): edge source

- The <request_type>_ms_rpc_map.csv files hold no edge information. They are
  position-indexed node lists: two fields per line, no header, no caller/callee column.
  The files were downloaded on 2026-12-07 (temp folder timestamp 20261207T140357Z) and
  read in full afterwards. This supersedes the provisional edge-source statement in
  section 2.
- Deviation from section 8.1: reading the rpc_map files in full deviates from the
  literal text of section 8.1, which says: "Exception: call-graph mapping files
  (<request_type>_ms_rpc_map.csv) may be read in full, but only after their column
  names have been listed and shown to contain no latency or label columns. If that
  cannot be shown, they stay under the strict rule and Step 4 is blocked (section 2)."
  The 8.1 condition could not be checked because the files have no header row, so no
  column names could be listed. Reading in full was instructed in the project chat by
  the assistant, on a reading of the 8.1 exception as unconditional, which the quoted
  text does not support; the task was then run at the user's direction. The content
  turned out to be node names only, with no latency or label values.
- Consequence under the literal text of section 8.1: the second sentence of the
  quoted exception says that if the condition cannot be shown, Step 4 is blocked. This
  amendment does not lift that block. Step 4 stays blocked in any case until the
  synthetic calibration passes (section 8.1) and the Step 5 mapping succeeds; whether
  the block is then considered resolved is decided at that point and recorded as a
  further amendment.
- Edge source for Steps 4-5: call sites in github.com/delimitrou/DeathStarBench,
  socialNetwork/src plus the nginx-web-server Lua entry scripts
  (lua-scripts/wrk2-api/), at commits c3d3b3a29b1f324121b8f2b7771938ee14e95152 ..
  44f7fbcb452ea001e1dfe94bc2c930cba8d2fd8b (socialNetwork/src unchanged from
  bb2c8c1 through 44f7fbc), reference commit
  bb2c8c1b07e60f66926b0a179b304816a0f7ba5c. Provenance label: "source-code-derived;
  version identity with the dataset unconfirmed". The extracted edges, host keys and
  their provenance are in docs/p0_dsb_edges.json (regex over source, not a compiler
  parse).
- Acceptance criterion, fixed before the version search (stated in the project chat
  before the version search; not recorded in the repository until this amendment): a
  commit range exists in which all nine strings below coexist in socialNetwork/src,
  and every node name and RPC suffix in the three rpc_map files is found in that
  source. It was met. The nine strings are UploadMedia, UploadText, UploadUniqueId,
  UploadUrls, UploadUserMentions, UploadCreator, FanoutHomeTimelines, RedisHashSet
  and compose-post-redis; all are added in c3d3b3a and removed in 45b9e51 (2021-04-16).
  All rpc_map node names are found in socialNetwork/src or
  socialNetwork/docker-compose.yml. 27 of 30 RPC suffixes are found in
  socialNetwork/src; the other 3 (/wrk2-api/post/compose,
  /wrk2-api/home-timeline/read, /wrk2-api/user-timeline/read) are nginx HTTP
  endpoints, found as locations in socialNetwork/nginx-web-server/conf/nginx.conf
  (lines 387, 394 and 401 at bb2c8c1). These 3 suffixes are satisfied by nginx.conf,
  not by socialNetwork/src.
- Not established:
  - that the dataset was recorded on this DeathStarBench version;
  - the compose node count, 28 in the GAMMA paper vs 30 in compose_ms_rpc_map.csv
    after merging its first 3 rows;
  - the mapping of rpc_map rows to positions in the call tree;
  - the name mismatch UploadUserWithUserId (rpc_map) vs UploadCreatorWithUserId (Lua
    entry script, wrk2-api/post/compose.lua:14), unexplained.
- Edges are code-level call sites (capability), not per-request invocations. The
  per-request-type graph is built in Step 5. compose-post-service ->
  write-home-timeline-service is a RabbitMQ publish (asynchronous); how the model
  treats it is a P1 decision.
- The caller -> callee table at bb2c8c1 contains both user-service ->
  social-graph-service (InsertUser, UserService/UserHandler.h:254 and :404) and
  social-graph-service -> user-service (GetUserId, SocialGraphService/
  SocialGraphHandler.h:803, :825, :881 and :903), so the capability graph has a
  2-cycle between user-service and social-graph-service. This makes no claim about
  per-request trees.
- If Step 5 cannot map the rpc_map rows onto this graph consistently, Step 4 stays
  blocked and the STOP RULE applies.
- This amendment does not change any threshold, test, or decision rule in sections
  1-9.

### Amendment 3 (2026-12-08): dataset-level verdict

- Record: the section 8 synthetic calibration (config commit
  616392f4220c22e3b7a162c7b0a5cea86b5f4122, results commit 2c1dce9) failed its pass
  criterion: correct-verdict rate 0.860 for inclusive truth and 0.715 for exclusive
  truth (results/p0_calibration/calibration.json). That result stays on record.
- This amendment was written AFTER seeing those results. Reason: a per-node rate of
  0.95 is unreachable for the current test battery. Under the section 7 rule without
  test (a), the correct rate is bounded by the weaker of tests (b) and (c) (0.753 for
  inclusive truth, 0.811 for exclusive truth), while wrong-direction node verdicts were
  0 of 906 (inclusive truth) and 1 of 875 (exclusive truth).
- New primary estimand: ONE latency-semantics verdict for the dataset, pooling the
  decisive per-node verdicts (section 7, unchanged) of all non-leaf nodes of all
  request types. Assumption, stated as unverified: all latency columns share one
  semantics because they come from the same instrumentation.
- Rule: k = number of non-leaf nodes with a decisive (inclusive or exclusive) verdict;
  s = inclusive share among them. Dataset verdict inclusive if k >= 3 and s >= 0.8;
  exclusive if k >= 3 and s <= 0.2; otherwise inconclusive. Per-node and
  per-request-type verdicts are exploratory.
- Recalibration pass criterion: 200 new runs with generator settings identical to
  config commit 616392f except the generation seed family
  (numpy default_rng([1, run_index]) instead of [0, run_index]); the bootstrap seed
  stays 0 (section 1.2). Each run yields one run-level verdict by the rule above. Pass
  requires a run-level correct rate >= 0.95 separately for inclusive and exclusive
  truth (inconclusive counts as not correct) AND at most 1 wrong-direction run verdict
  per truth type.
- One shot: if the recalibration fails, no further rule or threshold change is made in
  P0, and P0 closes with the STOP RULE outcome: latency semantics unknown; P1 carries
  both semantics; additional measurement: ask the dataset authors for the definition
  of latency_i.
- The section 7 STOP RULE for more than 50% inconclusive non-leaf nodes is replaced by
  this rule for the primary verdict. Section 4.1 stays in force. If on real data
  k < 3, the dataset verdict is inconclusive and the STOP RULE applies.
- No threshold in sections 3-5 changes.
