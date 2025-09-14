#!/usr/bin/env python3
# plotting-graphs.py
# Generates three figures under ../src/outputs/plots/:
#   - standard_comparison.png
#   - sparse_comparison.png
#   - dense_comparison.png

import glob
import os
import re
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------- Config ----------
BASE_PATH = Path("../src/outputs")
LL_DIR = BASE_PATH / "ll"
PAT_DIR = BASE_PATH / "pat"
PLOTS_DIR = BASE_PATH / "plots"

# If your dense/sparse datasets have known input sizes (n), put them here.
# Replace 1000 with the true sizes if different.
CUSTOM_DATASET_SIZES = {
    "dense": 1000,
    "sparse": 1000,
}

# Matplotlib style
plt.style.use("default")
plt.rcParams["figure.figsize"] = (14, 10)
plt.rcParams["font.size"] = 10
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.3


# ---------- Helpers ----------
def dataset_category(filename: str) -> str:
    """Return dataset category: 'dense', 'sparse', or 'standard'."""
    lower = filename.lower()
    if "dense" in lower:
        return "dense"
    if "sparse" in lower:
        return "sparse"
    return "standard"


def query_type_from_name(filename: str) -> str:
    """Return 'approximate' if partial tests, else 'exact'."""
    return "approximate" if "part" in filename.lower() else "exact"


def parse_input_size(filename: str, category: str) -> float:
    """
    Extract input dataset size n from filename if it contains numbers (2, 22, 1067).
    If not found and category is dense/sparse, fallback to CUSTOM_DATASET_SIZES.
    Returns NaN if cannot resolve (filtered out later).
    """
    nums = re.findall(r"\d+", filename)
    if nums:
        return float(max(int(x) for x in nums))
    if category in CUSTOM_DATASET_SIZES:
        return float(CUSTOM_DATASET_SIZES[category])
    return float("nan")


def load_stats_csvs(directory: Path) -> List[Tuple[str, pd.DataFrame]]:
    """
    Load all stats-*.csv files from a directory.
    Returns list of (filename, DataFrame).
    """
    files = sorted(glob.glob(str(directory / "stats-*.csv")))
    out: List[Tuple[str, pd.DataFrame]] = []
    for f in files:
        try:
            df = pd.read_csv(f)
            if not df.empty and {"bitCmps", "nodeAccess", "strCmps"}.issubset(
                df.columns
            ):
                out.append((os.path.basename(f), df))
        except Exception as e:
            print(f"[WARN] Failed to read {f}: {e}")
    return out


def aggregate_metrics(files: List[Tuple[str, pd.DataFrame]], who: str) -> pd.DataFrame:
    """
    Convert per-file dfs into one tidy DataFrame with averages and metadata.
    who: 'll' or 'pat'
    """
    rows = []
    for fname, df in files:
        cat = dataset_category(fname)  # dense/sparse/standard
        qtype = query_type_from_name(fname)  # exact/approximate
        n = parse_input_size(fname, cat)

        rows.append(
            {
                "impl": "linked_list" if who == "ll" else "patricia",
                "dataset_category": cat,
                "query_type": qtype,
                "input_n": n,  # input dataset size
                "num_queries": len(df),
                "file": fname,
                "avg_bit": df["bitCmps"].mean(),
                "avg_node": df["nodeAccess"].mean(),
                "avg_str": df["strCmps"].mean(),
            }
        )
    return pd.DataFrame(rows)


def merge_ll_pat(df_ll: pd.DataFrame, df_pat: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Merge two aggregated DataFrames into per-category tables."""
    all_df = pd.concat([df_ll, df_pat], ignore_index=True)
    # Filter out rows without a usable n
    all_df = all_df[np.isfinite(all_df["input_n"])]
    return {
        cat: sub.copy()
        for cat, sub in all_df.groupby("dataset_category", as_index=False)
    }


def _clip_positive(df: pd.DataFrame, cols: List[str]) -> pd.DataFrame:
    """Ensure columns are strictly positive for log-scale plotting."""
    out = df.copy()
    for c in cols:
        if c in out.columns:
            out[c] = out[c].astype(float).clip(lower=1e-9)
    return out


def plot_category(df_cat: pd.DataFrame, category: str, out_dir: Path) -> None:
    """
    Plot a single category into a four-panel figure:
      - avg bit comparisons vs n
      - avg node accesses vs n
      - avg string comparisons vs n
      - efficiency ratio (LL ops / Patricia ops) vs n
    Saves as <category>_comparison.png in out_dir.
    """
    if df_cat.empty:
        print(f"[INFO] No data for category '{category}', skipping.")
        return

    # Make sure we don't have zeros for log plots
    df_cat = _clip_positive(df_cat, ["avg_bit", "avg_node", "avg_str"])
    df_cat = df_cat.sort_values(by=["input_n", "impl", "query_type"])

    color_map = {"linked_list": "#c0392b", "patricia": "#2980b9"}
    marker_map = {"exact": "o", "approximate": "^"}
    label_map = {
        ("linked_list", "exact"): "Linked List (exact)",
        ("linked_list", "approximate"): "Linked List (approx)",
        ("patricia", "exact"): "Patricia (exact)",
        ("patricia", "approximate"): "Patricia (approx)",
    }

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle(
        f"{category.title()} Dataset: Linked List vs Patricia",
        fontsize=16,
        fontweight="bold",
    )

    # Panel 1: Avg bit comparisons vs n
    ax = axes[0, 0]
    used = set()
    for (impl, qtype), sub in df_cat.groupby(["impl", "query_type"]):
        x = sub["input_n"].values
        y = sub["avg_bit"].values
        label = label_map[(impl, qtype)]
        lbl = label if label not in used else None
        used.add(label)
        ax.plot(x, y, marker=marker_map[qtype], color=color_map[impl], label=lbl)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Input dataset size n (log)")
    ax.set_ylabel("Avg bit comparisons per query (log)")
    ax.set_title("Bit comparisons vs n")
    ax.legend(loc="best")

    # Panel 2: Avg node accesses vs n
    ax = axes[0, 1]
    used = set()
    for (impl, qtype), sub in df_cat.groupby(["impl", "query_type"]):
        x = sub["input_n"].values
        y = sub["avg_node"].values
        label = label_map[(impl, qtype)]
        lbl = label if label not in used else None
        used.add(label)
        ax.plot(x, y, marker=marker_map[qtype], color=color_map[impl], label=lbl)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Input dataset size n (log)")
    ax.set_ylabel("Avg node accesses per query (log)")
    ax.set_title("Node accesses vs n")
    ax.legend(loc="best")

    # Panel 3: Avg string comparisons vs n
    ax = axes[1, 0]
    used = set()
    for (impl, qtype), sub in df_cat.groupby(["impl", "query_type"]):
        x = sub["input_n"].values
        y = sub["avg_str"].values
        label = label_map[(impl, qtype)]
        lbl = label if label not in used else None
        used.add(label)
        ax.plot(x, y, marker=marker_map[qtype], color=color_map[impl], label=lbl)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Input dataset size n (log)")
    ax.set_ylabel("Avg string comparisons per query (log)")
    ax.set_title("String comparisons vs n")
    ax.legend(loc="best")

    # Panel 4: Efficiency ratio LL/Pat vs n (total ops = bit + node)
    ax = axes[1, 1]
    ratios: List[Tuple[float, float, str]] = []
    for qtype in ["exact", "approximate"]:
        sub = df_cat[df_cat["query_type"] == qtype]
        ll = sub[sub["impl"] == "linked_list"]
        pat = sub[sub["impl"] == "patricia"]
        ll_map = {float(n): r for n, r in ll.groupby("input_n")}
        pat_map = {float(n): r for n, r in pat.groupby("input_n")}
        common_ns = sorted(set(ll_map.keys()) & set(pat_map.keys()))
        for n in common_ns:
            ll_ops = ll_map[n]["avg_bit"].mean() + ll_map[n]["avg_node"].mean()
            pat_ops = pat_map[n]["avg_bit"].mean() + pat_map[n]["avg_node"].mean()
            if pat_ops > 0:
                ratios.append((n, ll_ops / pat_ops, qtype))

    if ratios:
        xs_exact = [n for n, r, q in ratios if q == "exact"]
        ys_exact = [r for n, r, q in ratios if q == "exact"]
        xs_appr = [n for n, r, q in ratios if q == "approximate"]
        ys_appr = [r for n, r, q in ratios if q == "approximate"]

        if xs_exact:
            ax.plot(
                xs_exact,
                ys_exact,
                marker=marker_map["exact"],
                color="#27ae60",
                label="Efficiency ratio (exact): LL/Pat",
            )
        if xs_appr:
            ax.plot(
                xs_appr,
                ys_appr,
                marker=marker_map["approximate"],
                color="#8e44ad",
                label="Efficiency ratio (approx): LL/Pat",
            )

    ax.axhline(1.0, color="gray", linestyle="--", alpha=0.6)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Input dataset size n (log)")
    ax.set_ylabel("LL total ops / Patricia total ops (log)")
    ax.set_title("Efficiency ratio (higher = LL slower)")
    ax.legend(loc="best")

    fig.tight_layout()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{category}_comparison.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    print(f"[OK] Saved: {out_path}")
    plt.close(fig)


def main() -> None:
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)

    ll_files = load_stats_csvs(LL_DIR)
    pat_files = load_stats_csvs(PAT_DIR)

    if not ll_files and not pat_files:
        print("[ERROR] No stats-*.csv files found.")
        return

    df_ll = aggregate_metrics(ll_files, who="ll")
    df_pat = aggregate_metrics(pat_files, who="pat")

    per_category = merge_ll_pat(df_ll, df_pat)

    # Generate separate figures
    for cat in ["standard", "sparse", "dense"]:
        df_cat = per_category.get(cat, pd.DataFrame())
        plot_category(df_cat, cat, PLOTS_DIR)


if __name__ == "__main__":
    main()
