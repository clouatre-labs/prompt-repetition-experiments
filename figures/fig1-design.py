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


BOX_TEXTS: list = []  # (text artist, patch) filled by box(); checked in main()


def box(ax, x, y, w, h, text, fc, tc="white", fs=9, bold=False):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=DARK, lw=0.8)
    ax.add_patch(patch)
    artist = ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc,
                     fontweight="bold" if bold else "normal", linespacing=1.3)
    BOX_TEXTS.append((artist, patch))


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

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(10, 5.2), gridspec_kw={"width_ratios": [1, 1.25]})
    for ax in (ax_l, ax_r):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")

    # --- Part I: pilot series -------------------------------------------------
    ax_l.set_title("Part I: exploratory pilots\nExp1 to Exp4", fontsize=12, fontweight="bold",
                   loc="left", linespacing=1.4)
    box(ax_l, 0.3, 7.9, 9.4, 1.2, "5 control + 5 treatment runs per experiment", "#4D4D4D", fs=10)
    y = 6.2
    for label, model, runs, task in pilots:
        box(ax_l, 0.3, y, 2.2, 1.2, f"{label}\n{runs} runs", BLUE, fs=10, bold=True)
        ax_l.text(2.8, y + 0.6, f"{task}\n{model}", fontsize=9.5, va="center", color=DARK, linespacing=1.3)
        y -= 1.45
    box(ax_l, 0.3, 0.5, 9.4, 1.1, "binary rubric, single unvalidated LLM judge\nexploratory: no confirmatory claim",
        "#8C8C8C", fs=9.5)

    # --- Part II: Exp5 ---------------------------------------------------------
    ax_r.set_title(f"Part II: pre-registered Exp5\n{len(models)} models x 2 arms x n = {n_arm[models[0]]}",
                   fontsize=12, fontweight="bold", loc="left", linespacing=1.4)
    box(ax_r, 0.3, 7.9, 9.4, 1.2, "one task: PHP grammar scout (aptu-coder#1864)\nprotocol deposited before the first run",
        "#4D4D4D", fs=10)
    y = 5.9
    for m in models:
        box(ax_r, 0.3, y, 4.3, 1.4, f"{m}\n{n_arm[m]} control + {n_arm[m]} treatment", BLUE, fs=9, bold=True)
        for k, fc in enumerate((BLUE, ORANGE, BLUE, ORANGE)):
            ax_r.add_patch(plt.Rectangle((4.85 + 0.95 * k, y + 0.2), 0.8, 1.0, fc=fc, ec=DARK, lw=0.8))
        ax_r.text(8.75, y + 0.7, "...", fontsize=12, va="center", ha="center")
        y -= 1.7
    box(ax_r, 0.3, 2.3, 9.4, 1.6,
        "executable score, 0 to 3\npre-registered exclusion rule applied\n"
        f"{n_total} runs: {n_excluded} excluded, {n_total - n_excluded} analysed", "#8C8C8C", fs=9.5)
    ax_r.text(0.3, 1.75, "odd run = control, even run = treatment, interleaved in plan order", fontsize=9.5, va="center",
              color=DARK)
    ax_r.add_patch(plt.Rectangle((0.3, 0.85), 0.5, 0.5, fc=BLUE, ec=DARK, lw=0.8))
    ax_r.text(1.0, 1.1, "control: task prompt once", fontsize=9.5, va="center")
    ax_r.add_patch(plt.Rectangle((0.3, 0.1), 0.5, 0.5, fc=ORANGE, ec=DARK, lw=0.8))
    ax_r.text(1.0, 0.35, "treatment: task prompt twice, verbatim", fontsize=9.5, va="center")

    fig.tight_layout(pad=1.2)
    # Guard: no text may leave its axes horizontally or the canvas (titles may sit above the axes).
    fig.set_dpi(150)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax in (ax_l, ax_r):
        ab = ax.get_window_extent(renderer)
        for t in ax.texts + [ax.title]:
            if not t.get_text():
                continue
            tb = t.get_window_extent(renderer)
            assert tb.x0 >= ab.x0 - 1 and tb.x1 <= ab.x1 + 1, f"text leaves its axes: {t.get_text()!r}"
    for artist, patch in BOX_TEXTS:
        tb = artist.get_window_extent(renderer)
        pb = patch.get_window_extent(renderer)
        margins = (tb.x0 - pb.x0, pb.x1 - tb.x1, tb.y0 - pb.y0, pb.y1 - tb.y1)
        assert min(margins) >= 10, f"text too close to its box edge: {artist.get_text()!r} margins l/r/t/b {margins}"
    fig.savefig(OUT, dpi=150, bbox_inches="tight", pad_inches=0.25)
    print(f"Saved {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
