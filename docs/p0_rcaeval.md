# P0 Step 6 - RCAEval feasibility note (desk review)

Date: 2026-12-08. Method: desk review only. No archive was downloaded (limit 50 MB).
Pages read:

- [P] paper, arXiv abstract and HTML v5: https://arxiv.org/abs/2412.17015 and
  https://arxiv.org/html/2412.17015v5
- [G] GitHub README: https://github.com/phamquiluan/RCAEval
- [Z] Zenodo record: https://zenodo.org/records/14590730

Not read: the Hugging Face, Figshare and DOI pages linked from [G].

## What P1 needs

1. Per-service latency as a time series.
2. A call structure (parent -> child) on which to test inclusive vs exclusive latency.
3. Fault labels with a root-cause service and an injection time.
4. A size that can be handled on CPU.

## Per-dataset findings

| Item | RE1 | RE2 | RE3 |
|---|---|---|---|
| Systems | Online Boutique, Sock Shop, Train Ticket [Z][G] | same three [Z][G] | same three [Z][G] |
| Cases | 375, 125 per system [Z][G] | 270, 90 per system [Z][G] | 90, 30 per system [Z][G] |
| Fault types | CPU, MEM, DISK, DELAY, LOSS [P] | RE1 types plus SOCKET [P] | code-level F1-F5 [P]; README lists f1-f4 for SS and TT [G] |
| Modalities | metrics only; "does not include logs or traces" [P][Z] | metrics, logs, traces [P][Z] | metrics, logs, traces [P][Z] |
| Per-service latency column | not stated explicitly; implied by the DELAY indicator "the latency metric" [P] and by example names such as checkoutservice_latency [G] | same as RE1 | same as RE1 |
| Sampling interval | not found | not found | not found |
| Traces | none [P] | README: OB yes, SS N/A, TT yes [G]; paper gives suite-level trace counts only [P] | README: OB yes, SS N/A, TT yes [G] |
| Trace fields | n/a | timestamp, trace_id, span_id, service name, operation, duration, response code [P] | same [P] |
| Parent span id | n/a | not found | not found |
| Service call graph file | not found | not found | not found |
| Root-cause label | per case, in the directory name {benchmark}_{service}_{fault}_{instance} [G][P] | same | same |
| Injection time | inject_time.txt, Unix timestamp [G] | same | same |
| Zenodo sizes | OB 31.0 MB, SS 79.1 MB, TT 279.7 MB [Z] | OB 1.2 GB, SS 245.6 MB, TT 2.8 GB [Z] | OB 190.8 MB, SS 101.5 MB, TT 241.7 MB [Z] |
| Per-case folder size | not found | not found | not found |

Other facts:

- Total archive size is 5.2 GB, which expands to about 38 GB [G].
- Licence: CC BY 4.0 on [Z]. The README instead says the datasets are distributed under MIT [G], so the two sources conflict.
- Zenodo metadata says "Published January 3, 2024" but "Created January 3, 2025" [Z]. This inconsistency is not resolved.
- For RE2-SS and RE3-SS, trace availability conflicts: the README says N/A [G], while the paper reports trace counts at suite level [P].
- The ranges of metrics per case differ between the paper and the README for RE1-TT (212 vs 238 at the upper bound) [P][G].

## Feasibility verdict

- **RE1: ruled out for the P1 inclusive/exclusive question.** It has no traces and no call graph, so requirement 2 is not met. Latency per service is implied but not documented.
- **RE2: not feasible as stated.** No parent span id was found, and no call graph file was found, so a parent -> child structure cannot be confirmed from the documentation. Even the smallest RE2 archive (SS, 245.6 MB) exceeds the desk-review limit, and its traces are listed as N/A.
- **RE3: not feasible as stated.** The reasons are the same as for RE2. The smallest archive with traces is OB at 190.8 MB.

**Overall: RCAEval is ruled out as a P0/P1 primary dataset on the documented evidence.** It could become an option only if a sample case confirms parent span ids in traces.csv and per-service latency columns in metrics.json. That check needs a download above 50 MB, or a per-case download from the Hugging Face mirror (not reviewed here). It would be a P1 decision, not a P0 one.

Structural correlation only. This note makes no causal claim.
