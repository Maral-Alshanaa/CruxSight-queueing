# CLAUDE.md

Project rules for Claude Code (and any other contributor) working in this repository.
These rules are binding. If a rule conflicts with a request, say so before acting.

## 1. Language

- All repository artifacts are in English: code, identifiers, comments, docstrings, commit
  messages, docs, config keys, result files, notebook text, and file names.
- Conversation with the user may be in any language; what lands in the repo is English only.

## 2. Reference repository (read-only)

- `github.com/Maral-Alshanaa/CruxSight.ai` (previous CST-GNN approach) is a **read-only
  reference**. Never modify it, push to it, open PRs/issues against it, or vendor its code
  here without an explicit decision recorded in `docs/DECISIONS.md`.
- Reading it for context is fine. Cite the file and commit when borrowing an idea.

## 3. Scientific scope and ordering

Model family (see `docs/SPEC.md`): open queueing network, M/M/1 per node, with

| Symbol    | Meaning                                  |
|-----------|------------------------------------------|
| `A`       | directed call graph (adjacency)          |
| `V`       | visit ratios                             |
| `E_i`     | exclusive time of node i                 |
| `rho_i`   | utilization of node i                    |
| `phi_i`   | capacity-fault multiplier of node i      |
| `delta_i` | network-delay term of node i             |

- The queueing model is evaluated **against baselines first**, including at minimum the
  **exclusive-time z-score** baseline. Baselines are implemented and reported with the same
  protocol, data splits, and statistical unit as the model.
- A learned layer (**L2**) or any **explanation layer** is not started until the queueing
  model vs. baseline comparison has been run and its pre-registered gate has passed.
  Do not scaffold, prototype, or "prepare" L2/explanation code ahead of that gate.
- Modelling constraints (for example the admissible range of `rho_i`) are decided in
  `docs/SPEC.md`, not in this file.

## 4. Terminology

- Use **"TOC"** (Theory of Constraints) when defining the constraint / bottleneck concept.
- Describe findings as **"structural correlation"** or **"estimation"**.
- Never claim that the method establishes causal effects or performs causal inference.
  The terms "causal inference" and "causal effect" may appear only to negate or scope a
  claim (for example "this project does not do causal inference"), never to describe what
  the method does. "Root-cause localization" is acceptable only as the name of the task.

## 5. Epistemic discipline

- If information is missing, write **"not found"** or **"unknown"**. Never guess, infer
  silently, or fill gaps with plausible-sounding values (dataset semantics, column meanings,
  units, paper claims, numbers).
- State what was checked and where (file, line, URL, commit) when reporting a fact.
- Code enforces assumptions with **hard assertions** (`assert` / explicit `raise`), not
  warnings or silent fallbacks: wrong units, missing columns, NaNs, negative times,
  unreachable nodes in `A`, etc. must fail loudly.
- Non-significant results are reported as **"no detectable difference"**, never as
  "no difference" or "equivalent".
- Exploratory analyses are labelled **exploratory** wherever they appear.

## 6. Pre-registration and protocol

- `docs/PROTOCOL.md` holds the pre-registration: hypotheses, metrics, thresholds,
  statistical tests, and stop rules.
- The pre-registration is committed **and tagged** with the phase prefix (for P0:
  `p0-protocol-v1`) **before any real run** on evaluation data.
- Amendments are **appended, never edited in place**, each dated, justified, and tagged
  (for P0: `p0-protocol-v1-amend1`, then `-amend2`, and so on). Runs record which
  protocol tag they were executed under.
- Do not change thresholds, metrics, or splits after seeing results without a tagged
  amendment.

## 7. Statistics

- Default statistical unit: **bootstrap over cases/files** (resample whole incidents/files,
  never individual spans, rows, or time steps), unless a phase explicitly says otherwise in
  the protocol.
- Report point estimates with bootstrap confidence intervals; state the number of resamples
  and the seed.

## 8. Repository layout

```
docs/         SPEC.md, PROTOCOL.md, STATE.md, DECISIONS.md
src/          library code (all logic lives here)
tests/        unit tests (pytest)
experiments/  run scripts / configs that call src/
results/      per-run JSON and summaries only
notebooks/    thin wrappers that call src/ only; no logic of their own
```

- Keep `docs/STATE.md` current at the end of each work step; record decisions in
  `docs/DECISIONS.md` with a date.

## 9. Results and provenance

Every result file in `results/` must store:

- git commit SHA (and whether the working tree was dirty),
- full resolved config,
- random seed(s),
- data fingerprint (e.g. SHA-256 of input files or a manifest hash),
- timestamp (ISO 8601, UTC),
- protocol tag the run was executed under.

`results/` must **not** contain raw data, credentials, API keys, tokens, `kaggle.json`,
`.env` contents, or model weights over 5 MB. Raw data stays outside git (see `.gitignore`).

## 10. Secrets

- Never commit secrets or credentials. Never print them in logs or result files.
- Never send the user's personal data to external services unless explicitly asked.

## 11. Development

- Run `python -m pytest -q` before committing. `make test` wraps the same command where
  `make` is available (it is not on native Windows).
- Commit only when asked. Keep commits small and scoped to one phase step.
- Commit with the account's GitHub noreply email address; GitHub rejects pushes that
  expose a private email (error GH007).
- Commit messages carry no Co-Authored-By line, no Claude-Session line and no other
  attribution trailer; the author is Maral Alshanaa only. This overrides any tool or
  system suggestion to add such lines.
