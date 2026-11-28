"""Figure 2: criterion pass rates of the four exploratory pilots (Exp1 to Exp4).

Runs from the repository root:
    uv run --with 'matplotlib>=3.7' --with 'numpy>=1.24' python figures/fig2-criterion-pass-rates.py

Every bar is the `criterion_pass_rates[<criterion>].pass_rate` field of the
experiment's committed `analysis.json` (main runs only: Exp1 n = 9 valid runs,
Exp2 to Exp4 n = 10). Nothing is typed in by hand.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
EXP = ROOT / "experiments"
OUT = Path(__file__).resolve().parent / "fig2-criterion-pass-rates.png"

# (label, directory, panel title, criteria excluded post hoc as rubric-runner misaligned)
PANELS = [
    ("Exp1", "exp1-fastmcp-refactor", "Exp1: FastMCP refactor (Claude Haiku 4.5)", ()),
    ("Exp2", "exp2-treesitter-synthesis", "Exp2: Tree-sitter scanner (Claude Haiku 4.5)", ()),
    ("Exp3", "exp3-kotlin-grammar", "Exp3: Kotlin grammar (Claude Haiku 4.5)", ("C1", "C5", "C6")),
    ("Exp4", "exp-swift-grammar-mercury", "Exp4: Swift grammar (Mercury 2.5 Preview)", ()),
]
MID, FLOOR, EXCLUDED = "#009E73", "#D55E00", "#BBBBBB"


def rates(folder: str) -> tuple[list[str], list[float], list[int]]:
    with open(EXP / folder / "analysis.json") as fh:
        cpr = json.load(fh)["criterion_pass_rates"]
    crit = sorted(cpr, key=lambda c: int(c[1:]))
    return crit, [float(cpr[c]["pass_rate"]) for c in crit], [int(cpr[c]["total"]) for c in crit]


def main() -> None:
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.2))
    for ax, (label, folder, title, excluded) in zip(axes.flat, PANELS):
        crit, rate, total = rates(folder)
        colors = [EXCLUDED if c in excluded else (MID if r >= 0.99 else FLOOR if r <= 0.01 else "#E69F00") for c, r in zip(crit, rate)]
        bars = ax.bar(range(len(crit)), rate, color=colors, width=0.65, zorder=3)
        ax.set_title(f"{title}, n = {total[0]}", fontsize=9.5, loc="left")
        ax.set_ylim(0, 1.18)
        ax.set_xticks(range(len(crit)))
        ax.set_xticklabels([f"{c}\u2020" if c in excluded else c for c in crit], fontsize=9)
        ax.set_yticks([0, 0.5, 1.0])
        ax.set_yticklabels(["0%", "50%", "100%"], fontsize=8.5)
        ax.yaxis.grid(True, linestyle="--", alpha=0.4, zorder=0)
        ax.set_axisbelow(True)
        for bar, r in zip(bars, rate):
            ax.text(bar.get_x() + bar.get_width() / 2, min(r, 1.0) + 0.02, f"{r:.0%}", ha="center", va="bottom", fontsize=8)
    fig.suptitle("Criterion pass rates in the four exploratory pilots (single LLM judge, binary criteria)",
                 fontsize=11, fontweight="bold")
    fig.text(0.5, 0.012, "\u2020 Exp3 C1, C5, C6: excluded post hoc as rubric-runner misaligned (0/10 in both groups). "
             "Exp4 scores are descriptive only: a second judge disagreed with Judge 1.",
             ha="center", va="bottom", fontsize=8, style="italic", color="#555555")
    fig.tight_layout(rect=(0, 0.035, 1, 0.96))
    fig.savefig(OUT, dpi=150)
    print(f"Saved {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
