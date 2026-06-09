"""
PeopleForBikes BNA (Bicycle Network Analysis) data loader.

Expected CSV schema (from cityratings.peopleforbikes.org or grace@peopleforbikes.org):
  city, state, country, latitude, longitude, pop_size,
  overall_score, people, opportunity, core_services,
  recreation, retail, transit,
  bna_year (or year column)

Usage:
    from src.bna import load_bna_csv, load_bna_multiyear
    df = load_bna_csv("data/raw/bna_2023.csv", year=2023)
"""

import pandas as pd
from pathlib import Path

# Canonical column names after normalization
BNA_COLS = {
    "overall_score": "bna_overall",
    "people": "bna_people",
    "opportunity": "bna_opportunity",
    "core_services": "bna_core_services",
    "recreation": "bna_recreation",
    "retail": "bna_retail",
    "transit": "bna_transit",
}


def load_bna_csv(filepath: str | Path, year: int | None = None) -> pd.DataFrame:
    """
    Load a single BNA CSV file and normalize column names.

    If `year` is None, tries to infer from a 'year' or 'bna_year' column.
    """
    df = pd.read_csv(filepath)
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # Rename to canonical names
    df = df.rename(columns=BNA_COLS)

    # Standardize city/state naming
    if "city" in df.columns:
        df["city"] = df["city"].str.strip()
    if "state" in df.columns:
        df["state"] = df["state"].str.strip().str.upper()

    # Assign year
    if year is not None:
        df["bna_year"] = year
    elif "bna_year" not in df.columns and "year" in df.columns:
        df = df.rename(columns={"year": "bna_year"})

    # Build a join key: lowercase city + state abbreviation
    if "city" in df.columns and "state" in df.columns:
        df["city_state_key"] = (
            df["city"].str.lower().str.strip() + "_" + df["state"].str.upper().str.strip()
        )

    # Keep numeric BNA scores as float
    bna_score_cols = [c for c in df.columns if c.startswith("bna_") and c != "bna_year"]
    df[bna_score_cols] = df[bna_score_cols].apply(pd.to_numeric, errors="coerce")

    return df


def load_bna_multiyear(
    data_dir: str | Path,
    pattern: str = "bna_*.csv",
) -> pd.DataFrame:
    """
    Load all BNA CSVs matching `pattern` in `data_dir`.
    Infers year from filename if not in the CSV (e.g., bna_2023.csv → 2023).
    """
    data_dir = Path(data_dir)
    frames = []
    for fp in sorted(data_dir.glob(pattern)):
        # Try to parse year from filename
        stem = fp.stem  # e.g. 'bna_2023'
        year = None
        for part in stem.split("_"):
            if part.isdigit() and len(part) == 4:
                year = int(part)
                break
        df = load_bna_csv(fp, year=year)
        frames.append(df)
        print(f"  ✓ {fp.name}: {len(df):,} cities, year={year}")
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
