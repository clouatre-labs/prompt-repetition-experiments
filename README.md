<div align="center">

# Ceiling Effects and Convergence: Null Results for Instruction Repetition in LLM-Agent Pipelines

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.19696593.svg)](https://doi.org/10.5281/zenodo.19696593)
[![Paper](https://img.shields.io/badge/preprint-zenodo-blue)](https://doi.org/10.5281/zenodo.20039271)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Sessions](https://img.shields.io/badge/sessions-120-green)](#experiments)
[![Messages](https://img.shields.io/badge/messages-8%2C974-blue)](#experiments)

## Abstract

**Context:** Prompt repetition is the verbatim duplication of an input, so that one copy of a query becomes two. It improves accuracy for non-reasoning large language models (LLMs) on retrieval and multiple-choice benchmarks.
**Objective:** We ask whether LLM agents run without enabled reasoning effort gain task success in multi-step pipelines from a verbatim second copy of their instructions, and whether the answer depends on the model.
**Method:** Four exploratory pilot experiments, each with one model, five runs per condition and a single unvalidated LLM judge, motivated a pre-registered confirmatory experiment. It ran two Claude Haiku generations with 20 runs per arm and model, an executable 0-to-3 score and a protocol deposited before the first run.
**Results:** After ten exclusions under the pre-registered exclusion rule, the rank-biserial effect of repetition is 0.17 for one generation and -0.01 for the other; both 95% bootstrap intervals include zero.
**Conclusions:** We find no effect for either model, and the all-runs reading agrees. The pilots add a documented rubric-runner co-design failure and the containment requirements that made the confirmatory run possible. All data are open.

</div>

---

## Associated Publication

**Clouatre, H., & Diogo Barry, A.** (2026). *Ceiling Effects and Convergence: Null Results for Instruction Repetition in LLM-Agent Pipelines.* Université de Bordeaux; INRS. Preprint: [10.5281/zenodo.20039271](https://doi.org/10.5281/zenodo.20039271).

- Paper PDF: [`paper/paper.pdf`](paper/paper.pdf); source: [`paper/paper.tex`](paper/paper.tex).
- Dataset (all versions): [10.5281/zenodo.19696593](https://doi.org/10.5281/zenodo.19696593).
- Companion blog post: [What a Null Result Taught Us About AI Agent Evaluation](https://clouatre.ca/posts/prompt-repetition-agent-evaluation/).

## The Question

Does repeating the instruction prompt verbatim improve task-success rates for LLM agents executing structured, criterion-graded software-engineering tasks, relative to a single-copy instruction baseline? More broadly, do prompt-level redundancy interventions that benefit non-reasoning models on retrieval benchmarks generalise to agentic settings with verifiable, multi-criterion success conditions?

## Design

The study has two parts. Part I is a pilot series (Exp1 to Exp4), labelled exploratory: one model per experiment, $n=5$ per condition, binary rubric scoring by a single LLM judge that was not independently validated. Part II is the pre-registered confirmatory experiment (Exp5): two models, a control and a treatment arm for each, $n=20$ per arm and model, executable fractional scoring, and a protocol deposited before the first run.

![Study design: four exploratory pilots with one model each, then the pre-registered Exp5 with two models, two arms, n = 20 per arm, interleaved run order.](figures/fig1-design.png)

*Figure 1: The two parts of the study. Sources: `experiments/*/analysis.json` (`n_per_group`) and `experiments/exp5-php-grammar-powered/plans/main.csv`, `analysis-output/analysis.json`.*

## Experiments

| Experiment | Part | Task | Delegate model | Scoring | Result in one sentence |
|---|---|---|---|---|---|
| [Exp1](experiments/exp1-fastmcp-refactor/) | Pilot | FastMCP session ID refactor analysis (read-only) | Claude Haiku 4.5 | 6 binary criteria, LLM judge | Five of six criteria saturated at 100% in both groups; delta +0.30, Fisher's exact p = 1.000. |
| [Exp2](experiments/exp2-treesitter-synthesis/) | Pilot | Tree-sitter AST scanner evaluation | Claude Haiku 4.5 | 7 binary criteria, LLM judge | Complete ceiling: all 10 runs scored 7/7 (U = 12.5, p = 1.000). |
| [Exp3](experiments/exp3-kotlin-grammar/) | Pilot | Kotlin grammar synthesis | Claude Haiku 4.5 | 7 binary criteria, LLM judge | Three criteria unreachable from the runner prompt (rubric-runner co-design failure); on the four reachable criteria U = 15, p = 0.6072. |
| [Exp4](experiments/exp-swift-grammar-mercury/) | Pilot | Swift grammar support (Mercury) | Mercury 2.5 Preview | 7 binary criteria, LLM judge | Control 4.2 vs treatment 4.0 of 7 (U = 15.0, p = 1.0); a second judge rejected most of Judge 1's passes, so the scores are descriptive only. |
| [Exp5](experiments/exp5-php-grammar-powered/) | Confirmatory | PHP grammar scout | Claude Haiku 4.5 and Claude Haiku 5-5 | Executable fractional score 0 to 3 | After 10 exclusions, r = 0.1667 [-0.2254, 0.5494] and r = -0.0069 [-0.3681, 0.3958]: no effect for either model. |

Totals: 120 main-run delegate sessions (30 in Exp1 to Exp3, 10 in Exp4, 80 in Exp5) and 8,974 messages (3,800 in Exp1 to Exp3, 5,174 in Exp5; Exp4 message counts were not archived). Badge command, run from the repository root:

```bash
jq -s 'map(.runs|length)|add' experiments/exp1-fastmcp-refactor/analysis.json experiments/exp2-treesitter-synthesis/analysis.json experiments/exp3-kotlin-grammar/analysis.json experiments/exp-swift-grammar-mercury/analysis.json   # 40
ls -d experiments/exp5-php-grammar-powered/outputs/*/ | wc -l   # 80
jq -s '[.[].runs[].messages]|add' experiments/exp1-fastmcp-refactor/analysis.json experiments/exp2-treesitter-synthesis/analysis.json experiments/exp3-kotlin-grammar/analysis.json   # 3800
jq -s 'map(.message_count)|add' experiments/exp5-php-grammar-powered/outputs/*/transcript.json   # 5174
```

## Results

### Part I: pilot series (Exp1 to Exp4, exploratory)

The pilots only motivate Part II: underpowered at $n=5$ per condition and scored by an unvalidated judge, they carry no confirmatory weight. Two calibration failure modes suppressed treatment signal: performance saturation (Exp1 and Exp2) and rubric-runner co-design misalignment (Exp3), where criteria required investigations absent from the runner prompt. Exp4 showed that revising the runner prompt did not by itself create headroom and that an unvalidated LLM judge can pass a criterion a second judge rejects in most sessions.

![Criterion pass rates of the four pilot experiments: Exp1 and Exp2 sit at ceiling, Exp3 has three unreachable criteria at floor, Exp4 has six of seven criteria at floor or ceiling.](figures/fig2-criterion-pass-rates.png)

*Figure 2: Criterion pass rates in the four pilots (main runs, single LLM judge). Every bar is `criterion_pass_rates[<criterion>].pass_rate` in the experiment's `analysis.json`.*

Per-criterion tables, per-run scores, the post-hoc exclusion of Exp3 C1, C5 and C6, the Exp4 second-judge check, token efficiency and the infrastructure confound are in [METHODOLOGY.md](METHODOLOGY.md) and in the paper.

### Experiment 5: pre-registered confirmatory experiment

Exp5 ran `claude-haiku-4-5` and `claude-haiku-5-5`, each with a control and a treatment arm of 20 runs, on the PHP grammar scout task (clouatre-labs/aptu-coder#1864). The outcome is the executable score `primary_total = C3 + C4 + C5` (0 to 3). The pre-registration was deposited as version 1.1.0 of the dataset record on 2026-11-27, before the first run; the label map was sealed afterwards and the 80 runs were spawned in interleaved order (odd run control, even run treatment) with 0 retries and no failure mode.

![Forest plot of the Exp5 per-model effects: both pre-registered intervals include zero and the all-runs sensitivity estimates lie close to zero.](figures/fig4-exp5-effects.png)

*Figure 4: Exp5 per-model rank-biserial effects with bootstrap 95% intervals (filled, 70 kept runs) and the all-80-runs sensitivity estimate (hollow, not pre-registered). Source: `experiments/exp5-php-grammar-powered/analysis-output/analysis.json`.*

| Model | n (treatment / control) | r | p | Bootstrap 95% CI |
|---|---|---|---|---|
| claude-haiku-4-5 | 18 / 18 | 0.1667 | 0.4002 | [-0.2254, 0.5494] |
| claude-haiku-5-5 | 16 / 18 | -0.0069 | 0.9862 | [-0.3681, 0.3958] |

Of the 80 runs, 10 were excluded under the pre-registered rule (all `contamination`: 9 for network access outside the fence, 1 for the number 1861 appearing in a tool result), leaving 70 runs (control 36, treatment 34). The pooled effect is 0.0799 and the co-reported outcome (`primary_total` minus C5) gives 0.1543 [-0.2285, 0.5464] and 0.0278 [-0.3715, 0.4236]. With all 80 runs included the effects are 0.0650 and -0.0700. The dated record is `experiments/exp5-php-grammar-powered/MAIN-RUN-2026-11-27.md`.

## Zenodo

- Dataset concept DOI (all versions): [10.5281/zenodo.19696593](https://doi.org/10.5281/zenodo.19696593).
- Version 1.1.0, the Exp5 pre-registration (published 2026-11-27 before the main run): [10.5281/zenodo.24611615](https://doi.org/10.5281/zenodo.24611615). The pre-registration is version 1.1.0 of the dataset record, not a separate record.
- Version 1.2.0 (2026-11-28), the Exp5 main-run data (`outputs/`, `scores.json`, `analysis-output/`): a new version of the same record, not a separate record; its version DOI is [10.5281/zenodo.24641406](https://doi.org/10.5281/zenodo.24641406).
- Version 1.3.0 (this release), restores the Experiment 1 and 2 raw delegate session logs and carries the corrected paper; its version DOI is [10.5281/zenodo.24664552](https://doi.org/10.5281/zenodo.24664552) (published 2026-11-29, one file `prompt-repetition-experiments-v1.3.0.zip`, 11,620,353 bytes, md5 `df699c88f6162b27170e462413898803`, sha256 `c8f6a9ac15e0518c5ed74bc519224b06a2fe6fa5de128097aa34ee403d40cd04`). Known issue: the Experiment 3 per-run message counts differ between `analysis.json`, `efficiency.json` and `sessions/` ([#156](https://github.com/clouatre-labs/prompt-repetition-experiments/issues/156)); `analysis.json` is the canonical source.
- Preprint: [10.5281/zenodo.20039271](https://doi.org/10.5281/zenodo.20039271) (concept DOI); version 1.3.0, this manuscript: [10.5281/zenodo.24664553](https://doi.org/10.5281/zenodo.24664553) (published 2026-11-29).

## Reproducing Exp5

The three verification commands, as in the [experiment README](experiments/exp5-php-grammar-powered/README.md#commands):

```bash
cd experiments/exp5-php-grammar-powered
uv sync
uv run pytest
uv run python -m pyflakes gen_recipes.py run.py tests
```

The main run itself (80 live delegate sessions; 1 h 48 min 39 s; USD 9.06 over the 70 kept runs and USD 10.22 over all 80, `cost.per_arm` and `cost.per_run` in `analysis-output`/`analysis.json`; the harness `accumulated_cost` is USD 11.56, the gap being the unpriced `claude-haiku-5-5` tier, see `experiments/exp5-php-grammar-powered/AMENDMENTS.md`):

```bash
uv run gen_recipes.py --plan plans/main.csv
uv run run.py --plan plans/main.csv --scratch /tmp/exp5-main-scratch --concurrency 2 --max-turns 60
```

Scoring, transcript export and the deterministic analysis (`analysis/analysis.py`, byte-identical on repeat runs) are documented in the experiment README and in [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md). Exp1 to Exp4 are reproducible by following `experiments/*/protocol.md` (Exp1 to Exp3) and `experiments/exp-swift-grammar-mercury/SUMMARY.md` (Exp4).

## Repository Layout

```text
README.md                     # This file: entry point
METHODOLOGY.md                # Pilot design, rubrics, Part I result tables, Exp5 pointer
DATA_DICTIONARY.md            # Schema of every data file, Exp5 included
CITATION.cff                  # Citation metadata (dataset, pre-registration, preprint)
figures/                      # README figures, each generated by its script from committed data
paper/                        # paper.tex, paper.pdf, refs.bib, tables, paper figures
experiments/
  exp1-fastmcp-refactor/      # Pilot: protocol.md, analysis.json, scores.json, label-map.json, sessions/, raw/
  exp2-treesitter-synthesis/  # Pilot: same layout, raw/ included
  exp3-kotlin-grammar/        # Pilot: same layout, no raw/ (delegate logs not preserved)
  exp-swift-grammar-mercury/  # Pilot: analysis.json, scores-main-run.json, SUMMARY.md, sessions/
  exp5-php-grammar-powered/   # Confirmatory: protocol.md, PRE-REGISTRATION.md, AMENDMENTS.md, README.md,
                               #   plans/, recipes/, run.py, gen_recipes.py, runner-prompt.md, label-map.json,
                               #   latency-log.jsonl, tool-log.jsonl, outputs/<run_id>/, scores.json,
                               #   scorer/, analysis/, analysis-output/, MAIN-RUN-2026-11-27.md
irr/                          # Second-judge check data (Exp1 to Exp3)
recipe/                       # Goose recipe used by the pilots (Scout/Guard architecture)
```

## Ethics, Funding and Data Availability

This research involves no human subjects. All experimental runs are automated LLM evaluations on coding tasks; scoring is blind to group labels. All protocols, prompts, session transcripts, scoring records, scorers and analysis outputs are in this repository under the Apache 2.0 license and archived on Zenodo. The research received no external funding and the authors declare no competing interests.

## Citation

```bibtex
@unpublished{clouatre2026ceilingeffects,
  title   = {Ceiling Effects and Convergence: Null Results for Instruction Repetition in {LLM}-Agent Pipelines},
  author  = {Clouatre, Hugues and Diogo Barry, Amadou},
  year    = {2026},
  doi     = {10.5281/zenodo.20039271},
  note    = {Preprint, Université de Bordeaux and INRS. Dataset: https://doi.org/10.5281/zenodo.19696593},
}
```

## License

[Apache License 2.0](LICENSE)
