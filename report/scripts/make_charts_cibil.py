"""Monochrome, academic-styled charts for the CIBIL chapter, built only from
model/cibil/metadata.json, never from retyped numbers.

Run with PY312: PY312 -I report/scripts/make_charts_cibil.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent.parent
META_PATH = ROOT / "model" / "cibil" / "metadata.json"
OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "charts"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update(
    {
        "font.family": "Times New Roman",
        "font.size": 11,
        "axes.edgecolor": "black",
        "axes.linewidth": 0.8,
        "grid.color": "#bbbbbb",
        "grid.linestyle": "--",
        "grid.linewidth": 0.5,
        "axes.grid": True,
        "figure.dpi": 300,
        "savefig.dpi": 300,
    }
)

MONO = ["#000000", "#555555", "#999999"]
HATCH = ["", "///", "..."]
meta = json.loads(META_PATH.read_text())
MODELS = ["gradient_boosting", "xgboost", "random_forest"]
MODEL_LABELS = {"gradient_boosting": "Gradient\nBoosting", "xgboost": "XGBoost", "random_forest": "Random\nForest"}
CLASSES = meta["classes"]


def savefig(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(OUT_DIR / name, dpi=300)
    plt.close(fig)
    print(f"  wrote {name}")


# ---------------------------------------------------------------------------
# Fig 3.10, holdout benchmark: accuracy / balanced accuracy / macro F1
# ---------------------------------------------------------------------------
def chart_benchmark() -> None:
    metric_keys = [("accuracy", "Accuracy"), ("balanced_accuracy", "Balanced accuracy"), ("macro_f1", "Macro F1")]
    x = range(len(MODELS))
    width = 0.25

    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    for i, (key, label) in enumerate(metric_keys):
        values = [meta["metrics"][m][key] for m in MODELS]
        offsets = [xi + (i - 1) * width for xi in x]
        ax.bar(offsets, values, width=width, color="white", edgecolor=MONO[0], linewidth=0.8, hatch=HATCH[i], label=label)

    ax.set_xticks(list(x))
    ax.set_xticklabels([MODEL_LABELS[m] for m in MODELS], fontsize=9)
    ax.set_ylabel("Score")
    ax.set_ylim(0.95, 1.0)
    ax.set_title("Holdout benchmark of the three trained models (10,268 rows)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), frameon=False, fontsize=8, ncol=3)
    fig.subplots_adjust(bottom=0.22)
    savefig(fig, "fig-3-10-cibil-benchmark.png")


# ---------------------------------------------------------------------------
# Fig 3.13, per-class F1 score by model
# ---------------------------------------------------------------------------
def chart_per_class_f1() -> None:
    x = range(len(CLASSES))
    width = 0.25

    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    for i, m in enumerate(MODELS):
        report = meta["metrics"][m]["classification_report"]
        values = [report[c]["f1-score"] for c in CLASSES]
        offsets = [xi + (i - 1) * width for xi in x]
        ax.bar(offsets, values, width=width, color="white", edgecolor=MONO[0], linewidth=0.8, hatch=HATCH[i], label=MODEL_LABELS[m].replace("\n", " "))

    ax.set_xticks(list(x))
    ax.set_xticklabels(CLASSES)
    ax.set_xlabel("Priority class")
    ax.set_ylabel("F1 score")
    ax.set_ylim(0.9, 1.01)
    ax.set_title("Per-class F1 score by model, holdout sample")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), frameon=False, fontsize=8, ncol=3)
    fig.subplots_adjust(bottom=0.2)
    savefig(fig, "fig-3-13-cibil-per-class-f1.png")


# ---------------------------------------------------------------------------
# Fig 3.14, historical priority-tier mix by gender and marital status
# ---------------------------------------------------------------------------
def chart_fairness_mix() -> None:
    audit = meta["test_group_audit"]
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.4))

    for ax, field, groups in (
        (axes[0], "GENDER", ["F", "M"]),
        (axes[1], "MARITALSTATUS", ["Married", "Single"]),
    ):
        x = range(len(CLASSES))
        width = 0.35
        for i, group in enumerate(groups):
            dist = audit[field][group]["priority_distribution"]
            values = [dist[c] for c in CLASSES]
            offsets = [xi + (i - 0.5) * width for xi in x]
            n = audit[field][group]["count"]
            ax.bar(offsets, values, width=width, color="white", edgecolor=MONO[0], linewidth=0.8, hatch=HATCH[i], label=f"{group} (n={n:,})")
        ax.set_xticks(list(x))
        ax.set_xticklabels(CLASSES, fontsize=9)
        ax.set_ylim(0, 0.7)
        ax.set_title(field.title() if field == "GENDER" else "Marital status", fontsize=10)
        ax.legend(loc="upper right", frameon=False, fontsize=7.5)

    axes[0].set_ylabel("Share of holdout rows")
    fig.suptitle("Historical priority-tier mix by gender and marital status, holdout sample", fontsize=10.5)
    savefig(fig, "fig-3-14-cibil-fairness-mix.png")


def main() -> None:
    chart_benchmark()
    chart_per_class_f1()
    chart_fairness_mix()


if __name__ == "__main__":
    main()
