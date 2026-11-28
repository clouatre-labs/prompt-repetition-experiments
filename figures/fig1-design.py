"""Figure 1: the two parts of the study (pilots, then the pre-registered Exp5 design).

Runs from the repository root:
    uv run --with 'matplotlib>=3.7' --with 'numpy>=1.24' python figures/fig1-design.py

Every value drawn is read from committed data:
  - pilot run counts: experiments/exp{1,2,3}-*/analysis.json and
    experiments/exp-swift-grammar-mercury/analysis.json (n_per_group)
  - Exp5 arms and run order: experiments/exp5-php-grammar-powered/plans/main.csv
  - Exp5 exclusions: experiments/exp5-php-grammar-powered/analysis-output/analysis.json
The output is deterministic (no randomness, fixed layout).
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
EXP = ROOT / "experiments"
EXP5 = EXP / "exp5-php-grammar-powered"
OUT = Path(__file__).resolve().parent / "fig1-design.png"

BLUE, ORANGE, GREY, DARK = "#0072B2", "#E69F00", "#B0B0B0", "#222222"


def pilot_runs() -> list[tuple[str, str, int, str]]:
    """(label, delegate model, runs in the main run, scoring) for Exp1 to Exp4."""
    import json

    spec = [
        ("Exp1", "exp1-fastmcp-refactor", "FastMCP refactor"),
        ("Exp2", "exp2-treesitter-synthesis", "Tree-sitter scanner"),
        ("Exp3", "exp3-kotlin-grammar", "Kotlin grammar"),
        ("Exp4", "exp-swift-grammar-mercury", "Swift grammar"),
    ]
    rows = []
    for label, folder, task in spec:
        with open(EXP / folder / "analysis.json") as fh:
            data = json.load(fh)
        rows.append((label, data["model"], 2 * int(data["n_per_group"]), task))
    return rows


def exp5_excluded() -> int:
    import json

    with open(EXP5 / "analysis-output" / "analysis.json") as fh:
        return int(json.load(fh)["exclusions"]["n_excluded"])


def exp5_rows() -> list[dict[str, str]]:
    with open(EXP5 / "plans" / "main.csv", newline="") as fh:
        return list(csv.DictReader(fh))


def box(ax, x, y, w, h, text, fc, tc="white", fs=9, bold=False):
    ax.add_patch(
        FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=DARK, lw=0.8)
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc,
            fontweight="bold" if bold else "normal", linespacing=1.3)


def main() -> None:
    pilots = pilot_runs()
    plan = exp5_rows()
    n_excluded = exp5_excluded()
    models = list(dict.fromkeys(r["model"] for r in plan))
    per_arm = {m: {g: 0 for g in ("control", "treatment")} for m in models}
    for r in plan:
        per_arm[r["model"]][r["group"]] += 1
    n_total = len(plan)
    n_arm = {m: v["control"] for m, v in per_arm.items()}
    assert all(v["control"] == v["treatment"] for v in per_arm.values()), "arms are unbalanced in plans/main.csv"

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(10, 4.7), gridspec_kw={"width_ratios": [1, 1.35]})

    # --- Part I: pilot series -------------------------------------------------
    ax_l.set_xlim(0, 10)
    ax_l.set_ylim(0, 10)
    ax_l.axis("off")
    ax_l.set_title("Part I: four exploratory pilots\nExp1 to Exp4, one model each", fontsize=11, fontweight="bold", loc="left")
    box(ax_l, 0.3, 8.4, 9.4, 1.1, "one delegate model per experiment, one task\n5 control + 5 treatment runs each",
        "#4D4D4D", fs=9)
    y = 6.9
    for label, model, runs, task in pilots:
        box(ax_l, 0.3, y, 2.0, 1.1, f"{label}\n{runs} runs", BLUE, fs=9, bold=True)
        ax_l.text(2.55, y + 0.55, f"{task}\n{model}", fontsize=8, va="center", color=DARK)
        y -= 1.25
    box(ax_l, 0.3, 0.9, 9.4, 1.0, "binary rubric, single LLM judge (not validated)\nno confirmatory claim",
        "#8C8C8C", fs=8.5)

    # --- Part II: Exp5 ---------------------------------------------------------
    ax_r.set_xlim(0, 10)
    ax_r.set_ylim(0, 10)
    ax_r.axis("off")
    ax_r.set_title(
        f"Part II: pre-registered Exp5\n{len(models)} models x 2 arms x n = {n_arm[models[0]]} = {n_total} runs",
        fontsize=11, fontweight="bold", loc="left",
    )
    box(ax_r, 0.3, 8.4, 9.4, 1.1, "one task: PHP grammar scout (aptu-coder#1864)\nprotocol deposited before the first run",
        "#4D4D4D", fs=9)
    y = 6.6
    for m in models:
        box(ax_r, 0.3, y, 3.3, 1.25, f"{m}\n{n_arm[m]} control + {n_arm[m]} treatment", BLUE, fs=8.5, bold=True)
        for k, fc in enumerate((BLUE, ORANGE, BLUE, ORANGE)):
            ax_r.add_patch(plt.Rectangle((3.75 + 1.05 * k, y + 0.15), 0.9, 0.95, fc=fc, ec=DARK, lw=0.8))
        ax_r.text(7.95, y + 0.62, "...", fontsize=11, va="center", ha="center")
        ax_r.text(8.3, y + 0.62, f"odd run = control, even run = treatment\ninterleaved in plan order",
                  fontsize=8, va="center", color=DARK)
        y -= 1.45
    box(ax_r, 0.3, 3.6, 9.4, 1.0,
        f"executable fractional score 0 to 3\npre-registered exclusion rule: {n_total} spawned, "
        f"{n_excluded} excluded, {n_total - n_excluded} analysed",
        "#8C8C8C", fs=8.5)
    ax_r.text(0.3, 2.3, "Legend", fontsize=8.5, fontweight="bold", color=DARK)
    ax_r.add_patch(plt.Rectangle((1.6, 2.25), 0.45, 0.45, fc=BLUE, ec=DARK, lw=0.8))
    ax_r.text(2.15, 2.47, "control: task prompt once", fontsize=8, va="center")
    ax_r.add_patch(plt.Rectangle((1.6, 1.65), 0.45, 0.45, fc=ORANGE, ec=DARK, lw=0.8))
    ax_r.text(2.15, 1.87, "treatment: task prompt twice (verbatim)", fontsize=8, va="center")
    ax_r.text(0.3, 0.6, "Sources: experiments/*/analysis.json (n_per_group), exp5-php-grammar-powered/plans/main.csv",
              fontsize=7.5, color=GREY)

    fig.tight_layout()
    fig.savefig(OUT, dpi=150)
    print(f"Saved {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
