"""
Census ACS data retrieval.

Target variables (Table B08006 / B08301):
  B08006_001E  Total commuters
  B08006_014E  Bicycle commuters
  B08301_019E  Walk commuters
  B08006_017E  Work-from-home (COVID control)

Usage:
    from src.census import fetch_acs_bike_commute
    df = fetch_acs_bike_commute(year=2022, geography='place', api_key=CENSUS_KEY)
"""

import os
import requests
import pandas as pd

BASE_URL = "https://api.census.gov/data/{year}/acs/acs1"

VARIABLES = {
    "B08006_001E": "total_commuters",
    "B08006_014E": "bike_commuters",
    "B08301_019E": "walk_commuters",
    "B08006_017E": "wfh_commuters",
    "NAME": "name",
}

# For small places that don't meet ACS 1-year threshold, fall back to 5-year
BASE_URL_5YR = "https://api.census.gov/data/{year}/acs/acs5"


def fetch_acs_bike_commute(
    year: int = 2022,
    geography: str = "place",          # 'place' or 'county'
    state: str = "*",                   # FIPS state code or '*' for all
    api_key: str | None = None,
    use_5yr: bool = False,              # Set True for small geographies
) -> pd.DataFrame:
    """
    Fetch ACS bike/walk commute data for all places (or counties) in a given year.

    Returns a DataFrame with columns:
        geoid, name, total_commuters, bike_commuters, walk_commuters,
        wfh_commuters, bike_mode_share, walk_mode_share
    """
    key = api_key or os.environ.get("CENSUS_API_KEY", "")
    url_template = BASE_URL_5YR if use_5yr else BASE_URL
    url = url_template.format(year=year)

    var_str = ",".join(VARIABLES.keys())
    params = {
        "get": var_str,
        "for": f"{geography}:*",
        "in": f"state:{state}" if state != "*" else None,
        "key": key,
    }
    params = {k: v for k, v in params.items() if v is not None}

    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()

    data = resp.json()
    header = data[0]
    rows = data[1:]

    df = pd.DataFrame(rows, columns=header)

    # Rename ACS variable codes → readable names
    df = df.rename(columns=VARIABLES)

    # Build GEOID
    if geography == "place":
        df["geoid"] = df["state"] + df["place"]
    elif geography == "county":
        df["geoid"] = df["state"] + df["county"]
    else:
        df["geoid"] = df.get("state", "") + df.get(geography, "")

    # Numeric conversion
    numeric_cols = ["total_commuters", "bike_commuters", "walk_commuters", "wfh_commuters"]
    df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors="coerce")

    # Drop rows with zero commuters (suppressed data)
    df = df[df["total_commuters"] > 0].copy()

    # Mode shares
    df["bike_mode_share"] = df["bike_commuters"] / df["total_commuters"]
    df["walk_mode_share"] = df["walk_commuters"] / df["total_commuters"]
    df["year"] = year

    keep_cols = [
        "geoid", "name", "year",
        "total_commuters", "bike_commuters", "walk_commuters", "wfh_commuters",
        "bike_mode_share", "walk_mode_share",
    ]
    return df[[c for c in keep_cols if c in df.columns]].reset_index(drop=True)


def fetch_acs_multiyear(
    years: list[int],
    geography: str = "place",
    api_key: str | None = None,
    use_5yr: bool = False,
) -> pd.DataFrame:
    """Fetch and concatenate ACS data across multiple years."""
    frames = []
    for yr in years:
        try:
            df = fetch_acs_bike_commute(year=yr, geography=geography,
                                        api_key=api_key, use_5yr=use_5yr)
            frames.append(df)
            print(f"  ✓ {yr}: {len(df):,} {geography}s")
        except Exception as e:
            print(f"  ✗ {yr}: {e}")
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
