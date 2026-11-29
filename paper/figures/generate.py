#!/usr/bin/env python3
"""Generate paper figures from experiment JSON data."""

import json
import pathlib
import re

import matplotlib

matplotlib.use("Agg")
from collections import defaultdict

import matplotlib.pyplot as plt
import numpy as np

BASE = pathlib.Path(__file__).parent.parent.parent / "experiments"
FIGS = pathlib.Path(__file__).parent

# Okabe-Ito colorblind-safe palette
CTRL_COLOR, TRT_COLOR = "#56B4E9", "#E69F00"
EXP_COLORS = {"exp1": "#E69F00", "exp2": "#56B4E9", "exp3": "#009E73"}


def wilson(p, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def load_per_group_criteria(exp_dir):
    """Return {cid: {label, ctrl_rate, ctrl_n, trt_rate, trt_n}} from scores.json."""
    sc_path = BASE / exp_dir / "scores.json"
    an_path = BASE / exp_dir / "analysis.json"

    sc_raw = json.loads(sc_path.read_text())
    an = json.loads(an_path.read_text())

    # Normalise scores list
    if isinstance(sc_raw, list):
        scores_list = sc_raw
    else:
        scores_list = sc_raw.get("scores", [])

    # Build group lookup from analysis.json runs dict (exp1/exp2) or scores field
    runs_meta = an.get("runs", {})

    ctrl = defaultdict(list)
    trt = defaultdict(list)

    for item in scores_list:
        run_id = item.get("run_id", "")

        # Determine group
        grp = item.get("run_group", None)
        if grp is None and isinstance(runs_meta, dict):
            meta = runs_meta.get(run_id, {})
            grp = meta.get("group", None)
        if grp is None:
            if "control" in run_id.lower():
                grp = "control"
            elif "treatment" in run_id.lower():
                grp = "treatment"
            else:
                m = re.search(r"(\d+)", run_id)
                if m:
                    grp = "control" if int(m.group(1)) % 2 == 1 else "treatment"

        # Criterion scores: two layouts, flat ints (exp1/exp2) or nested dicts (exp3)
        raw_scores = item.get("scores", None)
        if raw_scores is not None:
            # exp3: {"C1": {"score": 0, ...}, ...}
            crit_items = {
                k: (v["score"] if isinstance(v, dict) else v)
                for k, v in raw_scores.items()
                if re.match(r"C\d+$", k)
            }
        else:
            # exp1/exp2: flat {"C1": 1, ...} at top level
            crit_items = {k: item[k] for k in item if re.match(r"C\d+$", k)}

        for cid, score in crit_items.items():
            passed = 1 if score > 0 else 0
            if grp == "control":
                ctrl[cid].append(passed)
            elif grp == "treatment":
                trt[cid].append(passed)

    # Build label map
    cpr = an.get("criterion_pass_rates", {})
    rubric_path = BASE / exp_dir / "rubric.md"
    rubric_labels = {}
    if rubric_path.exists():
        for cid, label in re.findall(
            r"\| *(C\d+) *\| *(.*?) *\|", rubric_path.read_text()
        ):
            rubric_labels[cid] = label

    all_cids = sorted(
        set(list(ctrl.keys()) + list(trt.keys())), key=lambda x: int(x[1:])
    )

    result = {}
    for cid in all_cids:
        c = ctrl[cid]
        t = trt[cid]
        cr = sum(c) / len(c) if c else 0.0
        tr = sum(t) / len(t) if t else 0.0
        label = cpr.get(cid, {}).get("label") or rubric_labels.get(cid) or cid
        # Shorten very long labels to ≤25 chars
        if len(label) > 25:
            label = label[:22] + "…"
        result[cid] = {
            "label": label,
            "ctrl_rate": cr,
            "ctrl_n": len(c),
            "trt_rate": tr,
            "trt_n": len(t),
        }
    return result


def load_token_runs(exp_dir):
    """Return (ctrl_tokens, trt_tokens) lists for the experiment."""
    eff_path = BASE / exp_dir / "efficiency.json"
    if eff_path.exists():
        eff = json.loads(eff_path.read_text())
        runs = eff.get("runs", [])
        ctrl = [
            r["total_tokens"]
            for r in runs
            if r.get("group") == "control"
            and r.get("total_tokens")
            and r.get("valid", True)
        ]
        trt = [
            r["total_tokens"]
            for r in runs
            if r.get("group") == "treatment"
            and r.get("total_tokens")
            and r.get("valid", True)
        ]
        return ctrl, trt

    # Fallback: use token_analysis in analysis.json (exp3)
    an = json.loads((BASE / exp_dir / "analysis.json").read_text())
    ta = an.get("token_analysis", {})
    total = ta.get("total_tokens", {})
    all_runs = total.get("all_runs", {})
    ctrl = all_runs.get("control", {}).get("values", [])
    trt = all_runs.get("treatment", {}).get("values", [])
    return ctrl, trt


def load_crossover_runs(exp_dir):
    """Return one dict per valid run: run_id, group, total_tokens, messages.

    Tokens come from efficiency.json runs[] (valid == true only); messages come
    from analysis.json runs[run_id].messages (the canonical source).
    """
    eff = json.loads((BASE / exp_dir / "efficiency.json").read_text())
    an = json.loads((BASE / exp_dir / "analysis.json").read_text())
    an_runs = an.get("runs", {})
    rows = []
    for r in eff.get("runs", []):
        if r.get("valid") is not True or not r.get("total_tokens"):
            continue
        run_id = r["run_id"]
        rows.append(
            {
                "run_id": run_id,
                "group": r["group"],
                "total_tokens": r["total_tokens"],
                "messages": an_runs[run_id]["messages"],
            }
        )
    return rows


# ---- Figure 1: per-criterion pass rates ----

exp_configs = [
    ("exp1-fastmcp-refactor", "Exp 1: FastMCP Refactor"),
    ("exp2-treesitter-synthesis", "Exp 2: Tree-sitter Scanner"),
    ("exp3-kotlin-grammar", "Exp 3: Kotlin Grammar"),
]

fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.7), sharey=False)

for ax, (exp_dir, title) in zip(axes, exp_configs):
    data = load_per_group_criteria(exp_dir)
    cids = list(data.keys())
    x = np.arange(len(cids))
    width = 0.35

    ctrl_rates, ctrl_lo, ctrl_hi = [], [], []
    trt_rates, trt_lo, trt_hi = [], [], []
    floors = []
    short_labels = []

    for cid in cids:
        d = data[cid]
        short_labels.append(cid)
        cr, cn = d["ctrl_rate"], d["ctrl_n"]
        tr, tn = d["trt_rate"], d["trt_n"]

        ctrl_rates.append(cr)
        trt_rates.append(tr)
        lo, hi = wilson(cr, cn)
        ctrl_lo.append(cr - lo)
        ctrl_hi.append(hi - cr)
        lo, hi = wilson(tr, tn)
        trt_lo.append(tr - lo)
        trt_hi.append(hi - tr)
        floors.append(cr == 0.0 and tr == 0.0)

    ax.bar(
        x - width / 2,
        ctrl_rates,
        width,
        label="Control",
        color=CTRL_COLOR,
        alpha=0.85,
        yerr=[ctrl_lo, ctrl_hi],
        capsize=4,
        error_kw={"elinewidth": 1.2},
    )
    ax.bar(
        x + width / 2,
        trt_rates,
        width,
        label="Treatment",
        color=TRT_COLOR,
        alpha=0.85,
        yerr=[trt_lo, trt_hi],
        capsize=4,
        error_kw={"elinewidth": 1.2},
    )

    for i, is_floor in enumerate(floors):
        if is_floor:
            ax.text(
                x[i],
                0.03,
                "\u2020",
                ha="center",
                va="bottom",
                fontsize=11,
                color="gray",
            )

    ax.set_xticks(x)
    ax.set_xticklabels(short_labels, fontsize=8)
    ax.set_ylim(0, 1.15)
    ax.set_title(title, fontsize=9, fontweight="bold")
    if ax is axes[0]:
        ax.set_ylabel("Pass rate", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.legend(
    *axes[0].get_legend_handles_labels(),
    fontsize=7,
    loc="upper right",
    ncol=2,
    frameon=False,
)
fig.suptitle(
    "Per-criterion pass rates: control vs. treatment (Wilson 95% CI)",
    fontsize=9,
    x=0.02,
    ha="left",
)
fig.tight_layout(rect=(0, 0, 1, 0.93))
plt.savefig(FIGS / "pass-rates.png", dpi=150, bbox_inches="tight")
plt.close()
print("pass-rates.png written")

# ---- Figure 2: token usage box plots ----

fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.8))

for ax, (exp_dir, title) in zip(axes, exp_configs):
    ctrl_tok, trt_tok = load_token_runs(exp_dir)

    bp = ax.boxplot(
        [ctrl_tok, trt_tok],
        tick_labels=["Control", "Treatment"],
        patch_artist=True,
        widths=0.5,
        medianprops={"color": "black", "linewidth": 2},
    )
    bp["boxes"][0].set_facecolor(CTRL_COLOR)
    bp["boxes"][0].set_alpha(0.7)
    bp["boxes"][1].set_facecolor(TRT_COLOR)
    bp["boxes"][1].set_alpha(0.7)

    ax.set_title(title, fontsize=9, fontweight="bold")
    ax.tick_params(labelsize=7)
    if ax is axes[0]:
        ax.set_ylabel("Total tokens", fontsize=8)
    ax.yaxis.set_major_formatter(
        plt.FuncFormatter(
            lambda v, _: f"{v / 1e6:.1f}M" if v >= 1e6 else f"{v / 1e3:.0f}k"
        )
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

plt.suptitle("Total token usage by group and experiment", fontsize=9)
plt.tight_layout()
plt.savefig(FIGS / "token-efficiency.png", dpi=150, bbox_inches="tight")
plt.close()
print("token-efficiency.png written")

# ---- Figure 3: token impact vs. session length; sign follows turn reduction ----

# One row per valid run, loaded from the logged data; nothing per-run is literal.
crossover = {}
for exp_dir, _ in exp_configs:
    exp = exp_dir[:4]
    rows = load_crossover_runs(exp_dir)
    ctrl_med = float(
        np.median([r["total_tokens"] for r in rows if r["group"] == "control"])
    )
    trt = [
        dict(r, delta=(r["total_tokens"] - ctrl_med) / ctrl_med * 100)
        for r in rows
        if r["group"] == "treatment"
    ]
    # Centroid = (median treatment messages, median treatment delta)
    centroid = (
        float(np.median([r["messages"] for r in trt])),
        float(np.median([r["delta"] for r in trt])),
    )
    crossover[exp] = (rows, ctrl_med, trt, centroid)

    print(f"{exp}: control median tokens = {ctrl_med:,.0f}")
    for r in [x for x in rows if x["group"] == "control"] + trt:
        delta = "n/a" if r["group"] == "control" else f"{r['delta']:+.2f}%"
        print(
            f"  {r['run_id']:<18} {r['group']:<9} messages={r['messages']:>4} "
            f"total_tokens={r['total_tokens']:>10,} delta={delta}"
        )
    print(f"  centroid: ({centroid[0]:.0f} messages, {centroid[1]:+.2f}%)")

exp_display = {
    "exp1": "Exp 1 (turn reduction)",
    "exp2": "Exp 2 (no turn reduction)",
    "exp3": "Exp 3 (no turn reduction)",
}

fig, ax = plt.subplots(figsize=(5.6, 3.9))

# y=0 reference line
ax.axhline(y=0, color="#aaaaaa", linewidth=1.0, linestyle="--", zorder=0)

# Individual treatment runs
for exp, (_, _, trt, _) in crossover.items():
    ax.scatter(
        [r["messages"] for r in trt],
        [r["delta"] for r in trt],
        color=EXP_COLORS[exp],
        s=45,
        alpha=0.6,
        zorder=3,
        edgecolors="none",
        label=exp_display[exp],
    )

# Centroids (experiment medians) + labels
for exp, (_, _, _, (cx, cy)) in crossover.items():
    ax.scatter(
        cx,
        cy,
        color=EXP_COLORS[exp],
        s=220,
        facecolors="none",
        edgecolors=EXP_COLORS[exp],
        linewidths=2,
        zorder=5,
        marker="D",
    )
    # Label offsets keep every label off the points.
    label_offset = {"exp1": (0, 12), "exp2": (14, 0), "exp3": (14, 0)}[exp]
    label_ha = "center" if exp == "exp1" else "left"
    label_va = "bottom" if exp == "exp1" else "center"
    ax.annotate(
        exp.replace("exp", "Exp "),
        xy=(cx, cy),
        xytext=label_offset,
        textcoords="offset points",
        fontsize=8,
        fontweight="bold",
        color=EXP_COLORS[exp],
        ha=label_ha,
        va=label_va,
    )

ax.legend(
    fontsize=7,
    loc="upper center",
    bbox_to_anchor=(0.5, -0.22),
    frameon=False,
    ncol=3,
)

ax.set_xlabel("Treatment session length (messages)", fontsize=8)
ax.set_ylabel("Token delta (%, vs. control median)", fontsize=8)
ax.tick_params(labelsize=7)

all_msgs = [r["messages"] for (_, _, trt, _) in crossover.values() for r in trt]
span = max(all_msgs) - min(all_msgs)
ax.set_xlim(min(all_msgs) - 0.08 * span, max(all_msgs) + 0.08 * span)
ax.set_title("Prompt repetition token impact and turn reduction", fontsize=9)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

plt.tight_layout()
plt.savefig(FIGS / "session-length-crossover.png", dpi=150, bbox_inches="tight")
plt.close()
print("session-length-crossover.png written")
