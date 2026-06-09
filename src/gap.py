"""
Gap Index computation.

Gap Index = standardize(BNA_overall) - standardize(bike_mode_share)

  > 0  →  Infrastructure-Rich Underperformer ("potential unrealized")
  < 0  →  Demand Despite Barriers ("demand despite infrastructure deficit")
  ≈ 0  →  Aligned

Quadrant classification:
  Q1 (High BNA, High Share)  → "Success Cities"
  Q2 (High BNA, Low Share)   → "Infrastructure-Rich Underperformers"
  Q3 (Low BNA,  High Share)  → "Demand Despite Barriers"
  Q4 (Low BNA,  Low Share)   → "Laggards"

Usage:
    from src.gap import compute_gap_index, classify_quadrant
    df = compute_gap_index(df, bna_col='bna_overall', share_col='bike_mode_share')
"""

import numpy as np
import pandas as pd
from scipy import stats


def _zscore(series: pd.Series) -> pd.Series:
    """Robust z-score, returns NaN for constant series."""
    s = series.dropna()
    if s.std() == 0:
        return pd.Series(np.nan, index=series.index)
    return (series - s.mean()) / s.std()


def compute_gap_index(
    df: pd.DataFrame,
    bna_col: str = "bna_overall",
    share_col: str = "bike_mode_share",
    gap_col: str = "gap_index",
) -> pd.DataFrame:
    """
    Add z-scored BNA, z-scored mode share, and gap index columns to df.
    Operates on a copy; does not mutate input.
    """
    out = df.copy()
    out[f"z_{bna_col}"] = _zscore(out[bna_col])
    out[f"z_{share_col}"] = _zscore(out[share_col])
    out[gap_col] = out[f"z_{bna_col}"] - out[f"z_{share_col}"]
    return out


def classify_quadrant(
    df: pd.DataFrame,
    bna_col: str = "bna_overall",
    share_col: str = "bike_mode_share",
    quad_col: str = "quadrant",
    bna_threshold: float | None = None,
    share_threshold: float | None = None,
) -> pd.DataFrame:
    """
    Classify cities into 4 quadrants based on BNA score and bike mode share.
    Thresholds default to median of each column.
    """
    out = df.copy()
    bna_med = bna_threshold if bna_threshold is not None else out[bna_col].median()
    share_med = share_threshold if share_threshold is not None else out[share_col].median()

    conditions = [
        (out[bna_col] >= bna_med) & (out[share_col] >= share_med),
        (out[bna_col] >= bna_med) & (out[share_col] <  share_med),
        (out[bna_col] <  bna_med) & (out[share_col] >= share_med),
        (out[bna_col] <  bna_med) & (out[share_col] <  share_med),
    ]
    labels = [
        "Success Cities",
        "Infrastructure-Rich Underperformers",
        "Demand Despite Barriers",
        "Laggards",
    ]
    out[quad_col] = np.select(conditions, labels, default=pd.NA)
    return out


def top_gap_cities(
    df: pd.DataFrame,
    n: int = 20,
    gap_col: str = "gap_index",
    name_col: str = "name",
) -> dict[str, pd.DataFrame]:
    """Return top-n overperformers (positive gap) and underperformers (negative gap)."""
    sorted_df = df.dropna(subset=[gap_col]).sort_values(gap_col)
    return {
        "infrastructure_rich_underperformers": sorted_df.tail(n)[[name_col, gap_col]],
        "demand_despite_barriers": sorted_df.head(n)[[name_col, gap_col]],
    }
