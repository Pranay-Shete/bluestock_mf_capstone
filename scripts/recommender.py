"""
recommender.py — Bluestock Fintech Capstone | Day 6
Simple fund recommendation engine based on investor risk appetite.

Usage (CLI):
    python recommender.py --risk Low
    python recommender.py --risk Moderate --top 5

Usage (import):
    from recommender import recommend
    df = recommend("High", top_n=3)
"""

import argparse
import pandas as pd
from pathlib import Path

BASE = Path(__file__).parent

# ── Risk appetite → SEBI risk category mapping ─────────────────────────────
RISK_MAP = {
    "Low":      ["Low", "Moderately Low"],
    "Moderate": ["Moderate", "Moderately High"],
    "High":     ["High", "Very High"],
}

# ── Columns to display in recommendation table ─────────────────────────────
DISPLAY_COLS = [
    "scheme_name",
    "fund_house",
    "sub_category",
    "risk_category",
    "return_1yr_pct",
    "return_3yr_pct",
    "sharpe_ratio",
    "max_drawdown_pct",
    "expense_ratio_pct",
]


def load_data(base: Path = BASE) -> pd.DataFrame:
    """Merge performance metrics with fund master metadata."""
    perf_path = base / "data/processed/clean_performance.csv"
    fund_path = base / "data/raw/01_fund_master.csv"

    if not perf_path.exists():
        raise FileNotFoundError(f"Performance data not found at {perf_path}")
    if not fund_path.exists():
        raise FileNotFoundError(f"Fund master not found at {fund_path}")

    perf   = pd.read_csv(perf_path)
    master = pd.read_csv(fund_path)

    merged = perf.merge(
        master[["amfi_code", "scheme_name", "fund_house", "category",
                "sub_category", "risk_category", "expense_ratio_pct"]],
        on="amfi_code", how="left",
    )
    return merged


def recommend(
    risk_appetite: str,
    top_n: int = 3,
    sort_by: str = "sharpe_ratio",
    data: pd.DataFrame = None,
) -> pd.DataFrame:
    """
    Return top N fund recommendations for a given risk appetite.

    Parameters
    ----------
    risk_appetite : str
        One of 'Low', 'Moderate', 'High'
    top_n : int
        Number of funds to return (default 3)
    sort_by : str
        Metric to rank funds by. Default 'sharpe_ratio'.
        Options: 'sharpe_ratio', 'return_3yr_pct', 'return_1yr_pct', 'sortino_ratio'
    data : pd.DataFrame, optional
        Pre-loaded merged dataframe. If None, loads from disk.

    Returns
    -------
    pd.DataFrame
        Ranked fund recommendations with key metrics.
    """
    if risk_appetite not in RISK_MAP:
        raise ValueError(f"risk_appetite must be one of {list(RISK_MAP.keys())}")

    if data is None:
        data = load_data()

    allowed_cats = RISK_MAP[risk_appetite]
    subset = data[data["risk_category"].isin(allowed_cats)].copy()

    if subset.empty:
        print(f"[WARNING] No funds found for risk_category in {allowed_cats}")
        return pd.DataFrame()

    if sort_by not in subset.columns:
        raise ValueError(f"sort_by column '{sort_by}' not found in data.")

    # Rank by chosen metric (higher = better, so descending)
    top = (
        subset
        .sort_values(sort_by, ascending=False)
        .head(top_n)
        [[ c for c in DISPLAY_COLS if c in subset.columns ]]
        .reset_index(drop=True)
    )
    top.index += 1   # 1-based ranking
    return top


def print_recommendations(risk_appetite: str, top_n: int = 3) -> None:
    """Pretty-print recommendations to terminal."""
    print(f"\n{'='*65}")
    print(f"  Bluestock MF — Fund Recommendations")
    print(f"  Risk Appetite : {risk_appetite}")
    print(f"  Top           : {top_n} funds")
    print(f"{'='*65}")

    try:
        merged = load_data()
    except FileNotFoundError as e:
        print(f"[ERROR] {e}")
        return

    cats = RISK_MAP.get(risk_appetite, [])
    print(f"  Matching categories: {', '.join(cats)}")
    print(f"{'='*65}\n")

    recs = recommend(risk_appetite, top_n=top_n, data=merged)

    if recs.empty:
        print("  No recommendations available.")
        return

    # Pretty table
    col_widths = {
        "scheme_name":       35,
        "fund_house":        22,
        "sub_category":      18,
        "risk_category":     14,
        "return_1yr_pct":     9,
        "return_3yr_pct":     9,
        "sharpe_ratio":       8,
        "max_drawdown_pct":  10,
        "expense_ratio_pct":  9,
    }

    headers = {
        "scheme_name":       "Scheme Name",
        "fund_house":        "Fund House",
        "sub_category":      "Sub-Category",
        "risk_category":     "Risk",
        "return_1yr_pct":    "1yr Ret%",
        "return_3yr_pct":    "3yr CAGR%",
        "sharpe_ratio":      "Sharpe",
        "max_drawdown_pct":  "MaxDrawdown",
        "expense_ratio_pct": "Exp.Ratio",
    }

    visible_cols = [c for c in DISPLAY_COLS if c in recs.columns]
    header_row   = "  #  " + "  ".join(
        headers[c].ljust(col_widths[c]) for c in visible_cols
    )
    print(header_row)
    print("  " + "-" * (len(header_row) - 2))

    for rank, row in recs.iterrows():
        line = f"  {rank}.  "
        for c in visible_cols:
            val = row.get(c, "")
            if isinstance(val, float):
                cell = f"{val:.2f}".ljust(col_widths[c])
            else:
                cell = str(val)[:col_widths[c]].ljust(col_widths[c])
            line += cell + "  "
        print(line)

    print(f"\n  Ranked by Sharpe Ratio (higher = better risk-adjusted return).")
    print(f"  Always verify with latest AMFI data before investing.\n")


# ── CLI Entry Point ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Bluestock MF Fund Recommender",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--risk", type=str, choices=["Low", "Moderate", "High"],
        default="Moderate",
        help="Investor risk appetite (Low / Moderate / High)",
    )
    parser.add_argument(
        "--top", type=int, default=3,
        help="Number of fund recommendations to show (default: 3)",
    )
    parser.add_argument(
        "--all", action="store_true",
        help="Show recommendations for all three risk appetites",
    )

    args = parser.parse_args()

    if args.all:
        for appetite in ["Low", "Moderate", "High"]:
            print_recommendations(appetite, top_n=args.top)
    else:
        print_recommendations(args.risk, top_n=args.top)
