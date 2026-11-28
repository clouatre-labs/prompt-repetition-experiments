"""Figure 4: forest plot of the Exp5 per-model rank-biserial effects of prompt repetition.

Runs from the repository root:
    uv run --with 'matplotlib>=3.7' --with 'numpy>=1.26' --with 'scipy>=1.11' python figures/fig4-exp5-effects.py

Filled markers: the pre-registered estimate (70 kept runs), read from
experiments/exp5-php-grammar-powered/analysis-output/analysis.json
(`effect_size` for primary_total, `effect_size_minus_c5` for the co-reported
outcome). Hollow markers: the not-pre-registered all-runs sensitivity value
(80 runs, no exclusion), recomputed here from scores.json and label-map.json
with the sealed `analysis/stats.py` and checked against Table S1 of
MAIN-RUN-2026-11-27.md. Deterministic: the sensitivity estimate is closed-form.
"""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent
EXP5 = ROOT / "experiments" / "exp5-php-grammar-powered"
OUT = Path(__file__).resolve().parent / "fig4-exp5-effects.png"

OUTCOMES = [
    ("effect_size", "primary_total", "Primary: C3 + C4 + C5 (0 to 3)"),
    ("effect_size_minus_c5", "primary_total minus C5", "Co-reported: primary_total minus C5 (0 to 2)"),
]
BLUE, ORANGE, GREY = "#0072B2", "#E69F00", "#555555"


def load(path: Path) -> dict:
    with open(path) as fh:
        return json.load(fh)


def load_stats_module():
    spec = importlib.util.spec_from_file_location("exp5_stats", EXP5 / "analysis" / "stats.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def all_runs_effects(stats) -> dict[tuple[str, str], float]:
    """Per-model r over all 80 runs, keyed by (model, outcome field)."""
    arm = load(EXP5 / "label-map.json")["assignments"]
    scores = {s["run_id"]: s for s in load(EXP5 / "scores.json")["scores"]}
    out = {}
    for model in sorted({a["model"] for a in arm.values()}):
        for _, field, _ in OUTCOMES:
            if field == "primary_total":
                t = [scores[r]["primary_total"] for r, a in arm.items() if a["model"] == model and a["group"] == "treatment"]
                c = [scores[r]["primary_total"] for r, a in arm.items() if a["model"] == model and a["group"] == "control"]
            else:
                t = [scores[r]["C3"] + scores[r]["C4"] for r, a in arm.items() if a["model"] == model and a["group"] == "treatment"]
                c = [scores[r]["C3"] + scores[r]["C4"] for r, a in arm.items() if a["model"] == model and a["group"] == "control"]
            out[(model, field)] = stats.mann_whitney_r(t, c)["r"]
    return out


def table_s1() -> dict[tuple[str, str], float]:
    """(model, outcome) -> r, parsed from Table S1 of the dated main-run record."""
    text = (EXP5 / "MAIN-RUN-2026-11-27.md").read_text()
    rows = re.findall(r"^\| (primary_total(?: minus C5)?) \| (claude-haiku-[\d-]+) \| 20 \| 20 \| (-?[\d.]+) \|", text, re.M)
    return {(m, o): float(r) for o, m, r in rows}


def main() -> None:
    analysis = load(EXP5 / "analysis-output" / "analysis.json")
    stats = load_stats_module()
    hollow = all_runs_effects(stats)
    recorded = table_s1()
    assert hollow == recorded, f"all-runs r differs from MAIN-RUN Table S1: {hollow} vs {recorded}"

    models = sorted(analysis["effect_size"]["per_model"])
    labels, filled, lo, hi, hollow_vals = [], [], [], [], []
    for key, field, outcome_label in OUTCOMES:
        for m in models:
            e = analysis[key]["per_model"][m]
            labels.append((outcome_label, m, e["n1"], e["n2"], e["p"]))
            filled.append(e["r"])
            lo.append(e["bootstrap"]["low"])
            hi.append(e["bootstrap"]["high"])
            hollow_vals.append(hollow[(m, field)])

    fig, (ax, tx) = plt.subplots(1, 2, figsize=(10, 4.3), gridspec_kw={"width_ratios": [1.25, 1]})
    ys = list(range(len(labels)))[::-1]
    tx.set_axis_off()
    tx.text(0.0, 1.0, "r [bootstrap 95% CI]   p        all 80 runs", transform=tx.transAxes, fontsize=9,
            family="DejaVu Sans Mono", va="bottom", fontweight="bold")
    for y, r, l, h, hv, (outcome_label, m, n1, n2, p) in zip(ys, filled, lo, hi, hollow_vals, labels):
        ax.plot([l, h], [y, y], color=GREY, lw=2.0, zorder=2)
        ax.plot([l, h], [y, y], "|", color=GREY, ms=10, mew=1.5, zorder=2)
        color = BLUE if m == models[0] else ORANGE
        ax.scatter([hv], [y], s=90, facecolors="none", edgecolors=color, lw=1.8, zorder=4)
        ax.scatter([r], [y], s=80, color=color, zorder=5)
        tx.text(0.0, y, f"{r:+.4f} [{l:+.4f}, {h:+.4f}]  {p:.4f}   {hv:+.4f}", transform=tx.get_yaxis_transform(),
                va="center", fontsize=9, family="DejaVu Sans Mono")
    ax.axvline(0, color="black", lw=1)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{m}\n{outcome_label.split(':')[0]}: n = {n1} vs {n2}" for (outcome_label, m, n1, n2, _) in labels],
                       fontsize=9)
    ax.set_ylim(-0.7, len(labels) - 0.3)
    tx.set_ylim(ax.get_ylim())
    ax.set_xlim(-0.55, 0.62)
    ax.set_xticks([-0.5, -0.25, 0, 0.25, 0.5])
    ax.set_xlabel("Rank-biserial r of repetition (positive = treatment scored higher)", fontsize=9.5)
    ax.xaxis.grid(True, linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#333333", markeredgecolor="#333333", markersize=9,
               label=f"pre-registered estimate, {analysis['n_scored']} kept runs, bootstrap 95% CI"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="none", markeredgecolor="#333333", markersize=9,
               label="sensitivity estimate, all 80 runs (not pre-registered)"),
    ]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.02, 0.93), fontsize=9, frameon=False, ncol=1)
    fig.suptitle("Exp5: effect of prompt repetition on executable task success, per model", fontsize=11, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.80))
    fig.savefig(OUT, dpi=150)
    print(f"Saved {OUT.relative_to(ROOT)}")
    for lab, r, hv in zip(labels, filled, hollow_vals):
        print(f"{lab[1]:18s} {lab[0]:38s} r={r:+.4f} all-runs r={hv:+.4f}")


if __name__ == "__main__":
    main()
