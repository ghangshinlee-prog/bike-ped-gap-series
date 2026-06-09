"""
Spatial utilities for bike-ped gap series.

- Load Census TIGER Place boundaries
- Spatial join ACS/BNA data to geometries
- EJScreen block-group → Place aggregation

Usage:
    from src.spatial import load_tiger_places, spatial_join_places
"""

import geopandas as gpd
import pandas as pd
from pathlib import Path


def load_tiger_places(
    shp_path: str | Path,
    state_filter: list[str] | None = None,
    crs: str = "EPSG:4326",
) -> gpd.GeoDataFrame:
    """
    Load Census TIGER Place shapefile (cb_YYYY_us_place_500k.shp).
    Download from: https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html

    Args:
        shp_path: Path to .shp file
        state_filter: List of 2-digit FIPS codes to subset (e.g. ['06'] for CA)
        crs: Target CRS (default WGS84)
    """
    gdf = gpd.read_file(shp_path)
    gdf.columns = gdf.columns.str.lower()

    if state_filter:
        gdf = gdf[gdf["statefp"].isin(state_filter)]

    if gdf.crs is None or gdf.crs.to_epsg() != int(crs.split(":")[1]):
        gdf = gdf.to_crs(crs)

    # Build GEOID consistent with ACS
    if "geoid" not in gdf.columns and "statefp" in gdf.columns and "placefp" in gdf.columns:
        gdf["geoid"] = gdf["statefp"] + gdf["placefp"]

    return gdf.reset_index(drop=True)


def spatial_join_places(
    tabular_df: pd.DataFrame,
    places_gdf: gpd.GeoDataFrame,
    join_on: str = "geoid",
) -> gpd.GeoDataFrame:
    """
    Merge tabular ACS/BNA data onto Place geometries by GEOID.

    Returns a GeoDataFrame ready for choropleth mapping.
    """
    merged = places_gdf.merge(tabular_df, on=join_on, how="left")
    return merged


def aggregate_blockgroups_to_place(
    bg_gdf: gpd.GeoDataFrame,
    places_gdf: gpd.GeoDataFrame,
    value_cols: list[str],
    agg: str = "mean",
    crs: str = "EPSG:5070",   # Albers Equal Area for area-weighted joins
) -> gpd.GeoDataFrame:
    """
    Area-weighted aggregation of block-group data (e.g. EJScreen) to Place level.

    Steps:
      1. Reproject both to equal-area CRS
      2. Spatial intersection (overlay)
      3. Weight each fragment by intersection area / original bg area
      4. Weighted sum/mean per Place

    Args:
        bg_gdf: Block-group GeoDataFrame with value_cols
        places_gdf: Place GeoDataFrame (must have 'geoid' column)
        value_cols: Columns to aggregate
        agg: 'mean' (area-weighted) or 'sum'
    """
    bg = bg_gdf.to_crs(crs).copy()
    pl = places_gdf[["geoid", "geometry"]].to_crs(crs).copy()

    bg["bg_area"] = bg.geometry.area
    intersection = gpd.overlay(bg, pl, how="intersection")
    intersection["frag_area"] = intersection.geometry.area
    intersection["weight"] = intersection["frag_area"] / intersection["bg_area"]

    result_rows = []
    for col in value_cols:
        if col not in intersection.columns:
            continue
        if agg == "mean":
            weighted = (
                intersection.groupby("geoid")
                .apply(lambda g: (g[col] * g["weight"]).sum() / g["weight"].sum())
                .rename(col)
            )
        else:  # sum
            weighted = (
                intersection.groupby("geoid")
                .apply(lambda g: (g[col] * g["weight"]).sum())
                .rename(col)
            )
        result_rows.append(weighted)

    agg_df = pd.concat(result_rows, axis=1).reset_index()
    return places_gdf.merge(agg_df, on="geoid", how="left")
