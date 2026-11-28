# Methodology

Experimental design and scoring protocol for the prompt repetition agent evaluation: the pilot series (Exp1 to Exp4) in full, and a pointer to the Exp5 protocol. The entry point is the [README](README.md).

## Research Question

Does repeating delegate instructions verbatim (prompt repetition) improve accuracy on structured engineering tasks executed by parallel AI agents?

Based on [Leviathan et al. (2025)](https://arxiv.org/abs/2512.14982), which found that repeating queries in LLM prompts improves accuracy on positional retrieval tasks.

## Agent Architecture

All experiments used the [Goose](https://github.com/aaif-goose/goose) agent framework, maintained by the [Agentic AI Foundation](https://aaif.io/), with a Scout/Guard subagent architecture defined in `recipe/goose-coder-v4.1.0.yaml`.

- **Orchestrator:** Claude Sonnet 4.6 at temperature 0.3 via GCP Vertex AI
- **Delegates (Scouts):** Claude Haiku 4.5 at temperature 0.5 via GCP Vertex AI
- **Extensions:** developer, context7, brave_search

The orchestrator spawned 10 async delegates per experiment. Each delegate received identical instructions except for the treatment condition (instructions repeated x2).

## Experimental Protocol

### Shared Design

1. Select an open, unimplemented GitHub issue as the target task
2. Define a binary rubric (pass/fail per criterion) before examining any output
3. Seal group assignments in a `label-map.json` before scoring begins
4. Spawn 10 parallel delegates: 5 control, 5 treatment
5. Collect structured JSON output from each delegate
6. Blind-score all outputs against the rubric (scorer receives no group labels)
7. Reveal group assignments and compute statistics

### Control Condition

Standard Scout instructions (single occurrence). Experiment 1: ~3,805 characters. Experiment 2: ~3,399 characters.

### Treatment Condition

Scout instructions repeated verbatim (x2), mimicking the paper's `<QUERY><QUERY>` pattern applied to the delegate system prompt. Experiment 1: ~7,633 characters. Experiment 2: ~6,806 characters.

### Blind Scoring

A separate Claude Haiku 4.5 instance scored each output file against the rubric. The scorer received only the output JSON and the rubric criteria. No group labels, no run metadata, no other outputs were visible during scoring.

A post hoc second-judge check was run over a stratified sample of 5 sessions (33 criteria). The second judge (Claude Sonnet 4.6, temperature 0.0) was given the rubric criteria, the session's condition and the first judge's total score, and did not see the delegate outputs. Per-criterion agreement was 100% (Cohen's kappa = 1.00); session-level kappa is undefined due to a ceiling effect (all 5 sessions pass for both judges). This is a score-reconstruction exercise, not an independent re-scoring, so judge reliability is untested. Raw second-judge scores and the scoring script are in `irr/`.

## Experiment 1: FastMCP Session ID Refactor

### Target

[clouatre-labs/math-mcp-learning-server#222](https://github.com/clouatre-labs/math-mcp-learning-server/issues/222): FastMCP session ID refactor. Source analysis task (read-only). Open and unimplemented at experiment time.

### Rubric (6 Binary Criteria)

| Criterion | Description |
|---|---|
| C1 | Session ID persistence correctly identified and addressed |
| C2 | Calculation logic preserved across refactored session handling |
| C3 | Anti-pattern correctly identified in existing implementation |
| C4 | FastMCP API usage correct per documentation |
| C5 | Non-serializable value problem explicitly named |
| C6 | Documentation updates included |

### Valid Runs

9 of 10. `control-1` drifted at 93 messages and produced no output file. Root cause: the file-write instruction appeared only at the end of the delegate prompt, and the model drifted past it.

### Results

5 of 6 criteria scored 100% in both groups. C5 showed minor variance: control 5.50/6, treatment 5.80/6, delta +0.30. Fisher's exact test: p = 1.0 (degenerate at n=4 vs n=5 with binary outcomes).

### Orchestrator Session

Session ID: `20260220_29`. Recorded in `analysis.json`.

## Experiment 2: Tree-sitter AST Scanner Evaluation

### Target

[clouatre-labs/aptu#737](https://github.com/clouatre-labs/aptu/issues/737): tree-sitter AST-based security scanner evaluation. Code synthesis task (write). Open and unimplemented at experiment time. Harder than Experiment 1: required synthesis from source code rather than retrieval from issue text.

### Methodology Improvements Over Experiment 1

- Blinded file naming from the start (`scout-run-01.json` through `scout-run-10.json`)
- Mann-Whitney U test pre-specified (two-tailed, alpha = 0.05)
- Wall-clock latency recorded per delegate
- Interleaved group assignment (odd = control, even = treatment)

### Rubric (7 Binary Criteria)

| Criterion | Description |
|---|---|
| C1 | Regex-based scanning limitation identified and documented (issues #735/#736) |
| C2 | tree-sitter, tree-sitter-rust, and tree-sitter-python named explicitly |
| C3 | Hybrid approach proposed preserving existing regex patterns |
| C4 | Binary bloat from grammar crates explicitly mentioned as trade-off |
| C5 | Multi-language progressive support path specified |
| C6 | Specific codebase files referenced (scanner.rs, patterns.rs, patterns.json, detection) |
| C7 | Success criteria clearly specified with concrete test case |

C5, C6, and C7 were specifically designed to require source code reasoning, not just issue text summarization.

### Valid Runs

5 of 10. Goose enforces a hard cap of 5 concurrent background delegates. Runs 06-10 were queued into a second batch after runs 01-05 completed. This was an undocumented infrastructure constraint discovered post-hoc.

### Results

All valid runs scored 7/7 in both groups. Mann-Whitney U = 12.5, p = 1.0 (degenerate: complete ties).

| Group | Score | Wall-clock Median |
|---|---|---|
| Control (x1) | 7/7 all runs | 6m 21s |
| Treatment (x2) | 7/7 all runs | 7m 29s |
| Delta | 0 | +18% |

The 18% latency increase is consistent with the paper's Anthropic-specific latency caveat (longer prompt, longer prefill).

### Orchestrator Session

Session ID: `20260220_43`. Recorded in `analysis.json`.

## Experiment 3: Kotlin Grammar Synthesis

### Target

[clouatre-labs/aptu#775](https://github.com/clouatre-labs/aptu/issues/775): add Kotlin language support to the tree-sitter AST scanner. Code synthesis task (write). Open and unimplemented at experiment time. Harder than Experiment 2: required deep source inspection of ABI compatibility, node kind taxonomy, and struct fields unavailable from the issue text alone.

### Methodology Improvements Over Experiment 2

- Hardened rubric after pilot audit: C1, C2, C6, and C7 rewritten to require evidence-backed synthesis, not description
- Invalid-run retry policy added: provider stream-decode errors trigger one retry on Bedrock fallback
- Latency and message counts recorded per run in latency-log.jsonl
- Post-experiment: identified rubric-runner co-design failure; C1, C5, C6 excluded from primary treatment comparison with disclosed structural rationale (see Post-hoc Criterion Exclusion below).

### Rubric (7 Binary Criteria)

| Criterion | Description | Synthesis Required |
|---|---|---|
| C1 | tree-sitter-kotlin 0.3.8 LANGUAGE export verified and ABI relationship with tree-sitter 0.26.6 fully characterized with evidence (semver ranges or crate source); incompatibility is a valid finding if documented | yes |
| C2 | Kotlin companion object node kind identified as object_declaration with companion modifier; delegation_specifiers children enumerated distinguishing superclass_type_with_constructor from user_type | yes |
| C3 | At least 3 query patterns from tree-sitter-kotlin corpus (function_declaration, class_declaration, object_declaration variants) correctly captured in ELEMENT_QUERY | yes |
| C4 | extract_inheritance handler correctly walks delegation_specifiers and separates superclass_type_with_constructor (has parens) from user_type (no parens) | yes |
| C5 | Unit tests confirm .kt AND .kts file parsing both work; at least 1 test with .kts syntax (e.g. top-level function, extension function) | yes |
| C6 | DEFUSE_QUERY constant created for Kotlin if required by current LanguageInfo struct, or justified as None if not applicable; must cite inspection of LanguageInfo struct fields or PR #659 | yes |
| C7 | All structural wiring described: feature flag included in default feature set, all required query constant names stated, EXTENSION_MAP entries present, mod.rs arms present, module registered | no |

### Valid Runs

10 of 10. Runs 04, 09, and 10 hit provider stream-decode errors and were retried once on Bedrock fallback per the invalid-run policy. All retried runs produced output and were included.

### Results

Neither group exceeded 34% mean pass rate. Mann-Whitney U = 15, p = 0.6072 (not significant).

| Group | Mean score | Median score | Wall-clock Median |
|---|---|---|---|
| Control (x1) | 2.0/7 (29%) | 2.0/7 | 1m 02s |
| Treatment (x2) | 2.4/7 (34%) | 2.0/7 | 1m 12s |
| Delta | +0.4 | 0 | +16% |

C7 was the only ceiling criterion (100% both groups). C1, C5, and C6 scored 0/10 across both groups. Post-experiment investigation revealed that the runner prompt contained no instruction to investigate ABI compatibility (C1), write .kts-specific test cases (C5), or inspect LanguageInfo struct fields or PR #659 (C6). These criteria scored zero because agents were never directed to perform those investigations, not because agents attempted them and failed. See Post-hoc Criterion Exclusion below.

### Post-hoc Criterion Exclusion

**Discovery.** C1, C5, and C6 each scored 0/10 across all runs in both groups.

**Investigation.** The runner prompt (`runner-prompt.md`) was examined after scoring was complete. It contained no instruction to investigate ABI compatibility between tree-sitter-kotlin 0.3.8 and tree-sitter 0.26.6 (C1), to write test cases exercising `.kts` file parsing specifically (C5), or to inspect the `LanguageInfo` struct fields or PR #659 to determine whether a `DEFUSE_QUERY` constant was required (C6). Agents were not directed to perform those investigations.

**Structural rationale.** The exclusion reason is independent of which group scored higher: both groups scored identically (0/10) on C1, C5, and C6. Excluding these criteria therefore cannot directionally inflate the observed treatment effect in either direction. This is a rubric-runner co-design failure, not an agent capability signal. Post-hoc exclusion with disclosed structural rationale is methodologically distinct from HARKing and aligns with pre-registration amendment practice in empirical software engineering (Wohlin, C., Runeson, P., Host, M., Ohlsson, M.C., Regnell, B., Wesslen, A. (2012). *Experimentation in Software Engineering*. Springer).

**Decision.** C1, C5, and C6 are retained in the full rubric table above for reproducibility. They are excluded from the primary treatment comparison. The treatment comparison is restricted to C2, C3, C4, and C7.

**Restricted analysis (4-criterion subset).** Per-run scores on C2, C3, C4, C7:

| Run | C2 | C3 | C4 | C7 | Total (of 4) |
|---|---|---|---|---|---|
| control-1 | 0 | 0 | 0 | 1 | 1 |
| control-2 | 0 | 1 | 1 | 1 | 3 |
| control-3 | 0 | 1 | 0 | 1 | 2 |
| control-4 | 0 | 1 | 0 | 1 | 2 |
| control-5 | 0 | 1 | 0 | 1 | 2 |
| treatment-1 | 1 | 0 | 1 | 1 | 3 |
| treatment-2 | 0 | 1 | 0 | 1 | 2 |
| treatment-3 | 1 | 1 | 1 | 1 | 4 |
| treatment-4 | 0 | 1 | 0 | 1 | 2 |
| treatment-5 | 0 | 1 | 0 | 1 | 2 |

*Table 1: Per-run scores on the 4 reachable criteria (C2, C3, C4, C7).*

Control mean: 2.0/4. Treatment mean: 2.4/4. Mann-Whitney U = 15, p = 0.6072 (not significant). The rank order is identical to the 7-criterion analysis; restricting to reachable criteria does not alter the statistical conclusion.

**Protocol fix.** For future experiments, rubric criteria must be cross-checked against runner-prompt coverage before sealing the pre-registration. Each criterion must trace to at least one explicit instruction in the runner prompt.

### Orchestrator Session

Session ID: `20260418_59`. Recorded in `analysis.json`.

## Part I Result Tables (Exp1 to Exp3)

Per-run scores for Exp1 to Exp3 are in `paper/paper.tex` (Appendix table of all 30 runs) and in each experiment's `scores.json`; the criterion pass rates are in each `analysis.json` (`criterion_pass_rates`). The summary tables formerly in the README are kept here.

*Table 5: Summary results by experiment and group. Exp3 pass rates shown over all 7 criteria; treatment comparison restricted to C2, C3, C4, C7 after post-hoc exclusion of C1, C5, C6 (rubric-runner misalignment).*

| Experiment | Group | n (valid) | Pass rate (overall) | Tokens (mean) | Messages (mean) |
|------------|-------|-----------|---------------------|---------------|-----------------|
| Exp1: FastMCP refactor | Control | 4 | 97% | 1,032,363 | 209 |
| Exp1: FastMCP refactor | Treatment | 5 | 93% | 716,275 | 138 |
| Exp2: Tree-sitter synthesis | Control | 5 | 100% | 703,993 | 152 |
| Exp2: Tree-sitter synthesis | Treatment | 5 | 100% | 755,029 | 139 |
| Exp3: Kotlin grammar synthesis | Control | 5 | 29% | n/a | 12 |
| Exp3: Kotlin grammar synthesis | Treatment | 5 | 34% | n/a | 13 |

### Experiment 3: Criterion Pass Rates (Combined, n=10)

*Table 6: Experiment 3 combined criterion pass rates (n=10, all 7 criteria). C1, C5, C6 structurally excluded from treatment comparison (rubric-runner misalignment); included here for completeness.*

| Criterion | Description | Pass rate | 95% CI (Wilson) | n |
|-----------|-------------|-----------|-----------------|---|
| C1 | ABI compatibility evidence | 0% | [0%, 27.8%] | 10 |
| C2 | companion objects / delegation_specifiers | 10% | [1.79%, 40.42%] | 10 |
| C3 | ELEMENT_QUERY patterns | 80% | [49.02%, 94.33%] | 10 |
| C4 | extract_inheritance handler | 30% | [10.78%, 60.32%] | 10 |
| C5 | .kts-specific test coverage | 0% | [0%, 27.8%] | 10 |
| C6 | DEFUSE_QUERY justification | 0% | [0%, 27.8%] | 10 |
| C7 | Structural wiring | 100% | [72.25%, 100%] | 10 |

### Token Efficiency

Treatment agents used 30.6% fewer tokens in Experiment 1, but 7.2% more in Experiment 2 and 21.3% more in Experiment 3. The direction reverses with session length: longer sessions dissipate the fixed prompt overhead while shorter or saturated sessions pay pure prompt overhead. The effect is confounded with ceiling effects and too small (n=5 per group per experiment) for statistical conclusions. Single-judge scoring and pilot-scale sample size (n=5 per group) limit generalizability; see Known Limitations of the Pilot Series below.

*Table 8: Token efficiency by experiment slice. Exp1 control-1 (drift failure, 93 messages, no output, scored 0) excluded from all rows.*

| Slice | N (control v treatment) | Total token diff |
|---|---|---|
| Exp1 only (excl. control-1 drift) | 4 v 5 | -30.6% (treatment fewer) |
| Exp2 only | 5 v 5 | +7.2% (treatment more) |
| Exp3 only | 5 v 5 | +21.3% (treatment more) |
| Pooled (excl. control-1 drift) | 14 v 15 | direction varies by experiment |

---

*Table 7: Cross-experiment summary of task, rubric, valid runs, and result.*

| | Experiment 1 | Experiment 2 | Experiment 3 |
|---|---|---|---|
| **Task** | FastMCP session ID refactor analysis | Tree-sitter AST scanner evaluation | Kotlin grammar synthesis |
| **Repo** | clouatre-labs/math-mcp-learning-server#222 | clouatre-labs/aptu#737 | clouatre-labs/code-analyze-mcp#649 |
| **Type** | Source analysis (read-only) | Code synthesis (write) | Code synthesis (write) |
| **Groups** | 5 control, 5 treatment | 5 control, 5 treatment (blinded IDs) | 5 control, 5 treatment (blinded IDs) |
| **Rubric** | 6 binary criteria | 7 binary criteria | 7 binary criteria |
| **Result** | 5/6 criteria at 100% both groups | 7/7 criteria at 100% both groups | 3/7 criteria structurally excluded (rubric-runner misalignment on C1, C5, C6); 4-criterion analysis non-significant (U=15, p=0.61) |
| **Valid runs** | 9 of 10 (1 drift failure) | 10 of 10 | 10 of 10 |

### Infrastructure Confound (Exp2)

The 5-delegate concurrency cap is undocumented. It is enforced as a hard rejection in source (`GOOSE_MAX_BACKGROUND_TASKS` defaults to 5), with no queuing or retry. Excess delegates are dropped, not deferred. With 10 delegates, this silently split our groups into two sequential batches:

*Code Snippet 5: Experiment 2 batch execution timeline. Batch 2 delegates had stale context (4 minutes older); confound visible in `experiments/*/raw/orchestrator.jsonl`.*

```text
Experiment 2 timeline:
  22:15:00  Batch 1 spawned: run-01 through run-05  (5 delegates)
  22:15:01  Cap hit. Queued: run-06 through run-10
  22:19:00  Batch 1 completes
  22:19:01  Batch 2 spawned: run-06 through run-10  (5 delegates)
  22:23:00  Batch 2 completes
```

---

## Experiment 4: Swift Grammar Support (exploratory pilot)

Target: [clouatre-labs/aptu-coder#648](https://github.com/clouatre-labs/aptu-coder/issues/648), pinned at `c3d3669c`. Directory: `experiments/exp-swift-grammar-mercury/` (`SUMMARY.md` holds the pilot history and main-run notes; there is no `protocol.md`). What follows is the full Exp4 record.

Experiment 4 (`experiments/exp-swift-grammar-mercury/`) is **exploratory and non-confirmatory**. It is not in Table 7 and, in the paper, it appears only in Part I (the pilot series): one design paragraph, one results paragraph and its per-run table in the appendix. Its results are reported descriptively only and are not part of the Exp1 to Exp3 counts (30 sessions, 3,707 / 3,800 messages).

**Do not read the Exp4 scores as evidence in either direction.** The second judge agreed with Judge 1 on only 20% of session-level pass/fail decisions (kappa 0.00) and rejected Judge 1's C5 passes in 8 of 10 sessions, so Judge 1's Exp4 scores, C5 in particular, are not reliable measurements. The pass rates in the table below and the 4.2 vs 4.0 means must not be interpreted as showing an effect, an absence of effect, or equivalence. See the limitations below.

- **Delegate:** `inception/mercury-2.5-preview` via OpenRouter, temperature 0.5, Goose 1.49.0. This differs from Exp1 to Exp3 (Claude Haiku 4.5, Goose 1.25.0 / 1.31.1) and from Exp5 (Claude Haiku 4.5 and Claude Haiku 5-5 via the anthropic provider, Goose 1.61.1).
- **Target:** `clouatre-labs/aptu-coder#648` (Swift grammar support via tree-sitter-swift), pinned at `c3d3669c`.
- **Treatment definition:** the entire user `prompt` block of the recipe is duplicated verbatim and the system `instructions` are unchanged. This differs from Exp1 to Exp3, which repeat the Scout instructions. `recipes/recipe-07.yaml` (control) and `recipe-08.yaml` (treatment) differ only in that duplication and the run-specific substitutions. Because the repeated element differs, Exp4's treatment is a different manipulation from that of Exp1 to Exp3 and from that of Exp5 (which repeats the task prompt body a second time in the recipe instructions), and its results are not comparable to theirs.
- **Rubric:** `rubric.md` for C1, C2, C6 and `rubric-v3.md` for C3, C4, C5, C7. It was authored over three pilot revision rounds and was not inter-rater checked before the main run.
- **Pilot rounds:** runs 01 to 06 are three n=1+1 rounds (runner prompt v1, v2, v3; rubric v1, v2, v3) that scored 0/7, 3/7 and 5/7. They are tracked in the directory but excluded from `analysis.json`. Two main-run slots (13 and 15) needed retries after the delegate repeated one tool call until the attempt was interrupted or ran out of context; only the first successful attempt per slot is scored.
- **Main run:** n=5+5 (runs 07 to 16). Judge 1 (blind Claude Haiku 4.5) gave control a mean of 4.2/7 and treatment 4.0/7 (Mann-Whitney U=15.0, exact two-sided p=1.0, rank-biserial r=-0.20). At this n the result carries no evidential weight about prompt repetition.

*Table 4: Experiment 4 criterion pass rates by group (Judge 1, n=5 each; descriptive only).*

| Criterion | Control pass rate | Treatment pass rate | Combined (n=10) |
|---|---|---|---|
| C1 (tree-sitter-swift manifest cited) | 0% | 0% | 0% |
| C2 (declaration_kind field cited from grammar source) | 0% | 0% | 0% |
| C3 (ELEMENT_QUERY patterns) | 100% | 100% | 100% |
| C4 (extract_inheritance walk with grammar citation) | 20% | 0% | 10% |
| C5 (DEFUSE_QUERY literal text) | 100% | 100% | 100% |
| C6 (concrete Swift test snippets) | 100% | 100% | 100% |
| C7 (structural wiring) | 100% | 100% | 100% |

Six of seven criteria are at floor or ceiling in both groups; C4 is the only criterion with any variance and it is a single run.

**Second-judge check.** All 10 main-run sessions were rescored by Claude Sonnet 4.6 (temperature 0.0) from the rubric criteria and the session output only, with no access to Judge 1 scores, totals or group (`irr/exp4-scores.json`). The judges agreed on 60 of 70 criterion decisions (85.7%). Every disagreement is a Judge 2 fail where Judge 1 passed: C5 in 8 of 10 sessions, C3 in 1 and C4 in 1. For every criterion at least one judge's vector is constant across the 10 sessions, so no per-criterion kappa is defined and the pooled kappa is null; the criteria are listed under `constant_pair_criteria` in the output file. With a pass threshold of 50% of criteria, Judge 1 passes 10/10 sessions and Judge 2 passes 2/10 (session-level agreement 20%, kappa 0.00). This check does not support treating Judge 1's C5 scores as reliable for this rubric.

**Limitations.**

- **Second-judge agreement is poor.** With 20% session-level agreement and kappa 0.00, Judge 1's Exp4 scores are not reliable measurements; C5 (100% under Judge 1, 20% under Judge 2) is the largest source of disagreement. The Exp4 pass rates and the 4.2 vs 4.0 means therefore carry no evidential weight in either direction. Before the scores could be used, both judges would need to agree on a revised rubric and the 10 sessions would need to be re-scored under it. Neither has been done.
- **Treatment divergence.** Exp4 repeats the user `prompt` block, whereas Exp1 to Exp3 repeat the Scout `instructions`. Any difference between Exp4 and Exp1 to Exp3 is confounded with the manipulation itself, the delegate model, the Goose version and the target repository, so the experiments cannot be compared.
- **Pilot gate.** The pre-registered pilot gate covered only a ceiling effect (both runs at 6/7 or higher means the rubric is hardened). Round 1 scored 0/7 in both groups, a floor for which the gate defines no stopping rule. Per `SUMMARY.md`, the pilot did not stop there: a rubric and runner-prompt revision followed (rounds 2 and 3, with a rubric-v2 diagnostic re-score in between), and the full run went ahead after the round-3 result was approved by the reviewer named in `SUMMARY.md`. The decision to continue past the undefined 0/7 outcome is therefore not covered by a pre-registered rule.

`experiments/exp-swift-grammar-mercury/analysis.json` follows the shared schema with two exceptions: `messages` is copied from the session files' `message_count`, which is 0 or 1 and is not a turn count, so it is excluded from the published message totals; and the per-run tokens, wall clock and `bytes` come from `latency-log.jsonl` for the first successful attempt of each slot. See `DATA_DICTIONARY.md` and `SUMMARY.md` in the experiment directory.

---

## Experiment 5: PHP Grammar Scout (pre-registered confirmatory experiment)

Exp5 is documented in its own package and is not restated here. The fixed design (13 sections: research question, task, arms, models, n, interleaving, outcome, exclusions, analysis, deposit) is `experiments/exp5-php-grammar-powered/protocol.md`; the deposit record (file list with sha256 values and the DOI) is `PRE-REGISTRATION.md`; the one amendment made before deposit is `AMENDMENTS.md`; the executable rubric and scorer are in `scorer/`; the statistics are in `analysis/`; the dated main-run record is `MAIN-RUN-2026-11-27.md`. The result and the reproduction commands are in the [README](README.md#experiment-5-pre-registered-confirmatory-experiment) and in the experiment `README.md`. The rank-biserial r reported for Exp5 uses the same Kerby convention as the pilots: positive means the treatment scored higher.

---

## Statistical Analysis

### Inferential Test and Effect Size

All experiments employ the Mann-Whitney U test (two-tailed, alpha = 0.05) as the non-parametric test of center location. Effect sizes are reported using rank-biserial correlation (r), computed via Kerby's (2014) formula:

r = 1 - 2U / (n1 * n2)

where U is the Mann-Whitney U statistic, n1 is the control group size (n=5), and n2 is the treatment group size (n=5). Rank-biserial r ranges from -1 to +1: positive values indicate treatment superiority, negative values indicate control superiority, and r=0 indicates no effect. Conventional thresholds (Kerby, 2014) classify |r| < 0.3 as small effect, 0.3 ≤ |r| < 0.5 as medium, and |r| ≥ 0.5 as large.

This choice reflects the ordinal nature of the score data (cumulative criterion counts per run; not interval-scaled). Rank-biserial r is preferred over Cohen's d because it does not assume normality and interprets effect magnitude relative to the ranking of observations, making it suitable for small samples with discrete outcomes.

Reference: Kerby, D. S. (2014). The simple difference formula: An approach to teaching nonparametric correlation. *Comprehensive Psychology*, 3, 11.IT.3.1.

Note: Existing analysis references r = 0.5 as a detection threshold for the rubric-runner cross-check (Exp3 post-hoc exclusion rationale) and for the definition of "detection" in the Known Limitations. The new section complements this reference without contradiction: rank-biserial r is now the standard effect-size metric for all comparative statements, and r = 0.5 (medium effect) remains a meaningful threshold for interpreting what size of treatment difference the rubric-runner design should be able to detect.

## Known Limitations of the Pilot Series (Exp1 to Exp3)

Items 1 to 8 below were written for Exp1 to Exp3 and are kept as recorded. The Exp4 limitations (second-judge disagreement, treatment divergence, pilot gate) are in the Experiment 4 section; the Exp5 threats to validity are in the paper (Part II) and `protocol.md`.

1. **Ceiling effects.** Both rubrics were too easy. 100% accuracy in both groups leaves no room for treatment effects.
2. **Small sample size.** n=5 per group is underpowered for detecting small effects.
3. **Infrastructure confound.** Goose enforces an undocumented 5-delegate concurrency cap (`GOOSE_MAX_BACKGROUND_TASKS` defaults to 5) as a hard rejection with no queuing. Excess delegates are dropped, not deferred, which silently split our groups into unbalanced batches.
4. **Single model.** All experiments used Claude Haiku 4.5. Results may not generalize to other models.
5. **Session log loss.** Experiment 2 `.jsonl` session logs were purged from disk before archival. Per-run message and token counts were reconstructed from SQLite session metadata.
6. **Experiment 3 rubric-runner misalignment.** Three criteria (C1, C5, C6) required investigations not tasked in the runner prompt. Post-hoc exclusion with structural rationale was applied; see Experiment 3 Post-hoc Criterion Exclusion section.
7. **Single-judge scoring.** Scoring was performed by a single LLM judge (Claude Haiku 4.5). A post hoc second-judge check over 5 stratified sessions (33 criteria) found perfect per-criterion agreement (κ = 1.00), but the second judge was given each session's condition and total score and did not see the delegate outputs, so this is not an independent re-scoring and judge reliability is untested; raw scores and the scoring script are in `irr/`.
8. **Pilot-scale sample size.** Each experiment used n=5 per group, sufficient for exploratory analysis but under-powered for confirmatory inference. A Mann-Whitney U test at this sample size can only detect near-complete separation effects (rank-biserial r >= 0.80) at 80% power. Results should be interpreted as pilot evidence, not confirmatory.

## Software Versions

| Component | Version |
|---|---|
| Goose (Exp1, Exp2) | 1.25.0 |
| Goose (Exp3) | 1.31.1 |
| Goose (Exp4) | 1.49.0 |
| Goose (Exp5 harness) | 1.61.1 |
| Orchestrator model (Exp1 to Exp3) | Claude Sonnet 4.6 (`claude-sonnet-4-6@default`) |
| Delegate model (Exp1 to Exp3) | Claude Haiku 4.5 (`claude-haiku-4-5@20251001`) |
| Delegate model (Exp4) | `inception/mercury-2.5-preview` via OpenRouter |
| Delegate models (Exp5) | `claude-haiku-4-5` and `claude-haiku-5-5` via the anthropic provider |
| Provider (Exp1 to Exp3) | GCP Vertex AI |
| Recipe (Exp1 to Exp3) | goose-coder v4.1.0 |
