#!/bin/bash
# =============================================================
# Phase 1 Data Download Script
# Run from: bike-ped-gap-series/
# Usage: bash scripts/download_data.sh
# =============================================================

set -e  # exit on error

SPATIAL_DIR="data/spatial"
RAW_DIR="data/raw"

mkdir -p "$SPATIAL_DIR" "$RAW_DIR"

echo "============================================="
echo "  bike-ped-gap-series: Data Download"
echo "============================================="

# -------------------------------------------------------------
# 1. TIGER Place Boundary (Census, ~20MB)
# -------------------------------------------------------------
echo ""
echo "[1/4] TIGER Place boundary (cb_2023_us_place_500k)..."
TIGER_URL="https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_place_500k.zip"
TIGER_ZIP="$SPATIAL_DIR/cb_2023_us_place_500k.zip"

if [ ! -f "$SPATIAL_DIR/cb_2023_us_place_500k.shp" ]; then
    curl -L --progress-bar -o "$TIGER_ZIP" "$TIGER_URL"
    unzip -q "$TIGER_ZIP" -d "$SPATIAL_DIR/"
    rm "$TIGER_ZIP"
    echo "  ✓ TIGER Place shapefile saved → $SPATIAL_DIR/"
else
    echo "  ✓ Already exists, skipping"
fi

# -------------------------------------------------------------
# 2. TIGER Block Group Boundary (for EJScreen spatial join, ~50MB)
# -------------------------------------------------------------
echo ""
echo "[2/4] TIGER Block Group boundary (cb_2023_us_bg_500k)..."
BG_URL="https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_bg_500k.zip"
BG_ZIP="$SPATIAL_DIR/cb_2023_us_bg_500k.zip"

if [ ! -f "$SPATIAL_DIR/cb_2023_us_bg_500k.shp" ]; then
    curl -L --progress-bar -o "$BG_ZIP" "$BG_URL"
    unzip -q "$BG_ZIP" -d "$SPATIAL_DIR/"
    rm "$BG_ZIP"
    echo "  ✓ TIGER Block Group shapefile saved → $SPATIAL_DIR/"
else
    echo "  ✓ Already exists, skipping"
fi

# -------------------------------------------------------------
# 3. EJScreen 2024 Block Group CSV (~437MB)
#    NOTE: EPA discontinued public EJScreen access on 2025-02-05 (gaftp URL is
#    dead / 404). Source switched to the Harvard Dataverse archive (HELD
#    collection, doi:10.7910/DVN/RLR5AX), which serves the same file directly
#    as an uncompressed CSV (no unzip needed).
# -------------------------------------------------------------
echo ""
echo "[3/4] EJScreen 2024 Block Group CSV (~437MB, takes a few minutes)..."
EJSCREEN_URL="https://dataverse.harvard.edu/api/access/datafile/10775972"
EJSCREEN_CSV="$RAW_DIR/EJSCREEN_2024_BG.csv"

if [ ! -f "$EJSCREEN_CSV" ]; then
    curl -L --progress-bar -o "$EJSCREEN_CSV" "$EJSCREEN_URL"
    # Validate: must be a real CSV, not an HTML error page
    if head -c 200 "$EJSCREEN_CSV" | grep -qiE "<!DOCTYPE|<html"; then
        echo "  ✗ ERROR: download returned an HTML page, not a CSV." >&2
        echo "    The Dataverse link may have changed. Check:" >&2
        echo "    https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/RLR5AX" >&2
        rm -f "$EJSCREEN_CSV"
        exit 1
    fi
    echo "  ✓ EJScreen CSV saved → $EJSCREEN_CSV ($(du -h "$EJSCREEN_CSV" | cut -f1))"
else
    echo "  ✓ Already exists, skipping"
fi

# -------------------------------------------------------------
# 4. NOAA Climate Normals (state-level precipitation + temp)
#    Note: Full API pulls are in notebook 04_noaa_climate.ipynb
#          This just downloads the pre-compiled station normals CSV
# -------------------------------------------------------------
echo ""
echo "[4/4] NOAA Climate Normals placeholder..."
echo "  → Full NOAA data collected via notebook 04_noaa_climate.ipynb"
echo "     (requires NOAA API token: https://www.ncdc.noaa.gov/cdo-web/token)"

# -------------------------------------------------------------
echo ""
echo "============================================="
echo "  Download complete!"
echo "  Spatial files → $SPATIAL_DIR/"
echo "  Raw data      → $RAW_DIR/"
echo "============================================="
echo ""
echo "Next steps:"
echo "  1. Open notebooks/00_data_collection/03_ejscreen_load.ipynb"
echo "  2. Run to aggregate EJScreen BG → Place"
