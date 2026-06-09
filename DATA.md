# Data Sources

This repository ships **code, figures, and small derived result tables only**.
Raw input data (large downloads, licensed redistributions) are **not committed** —
they are reconstructed by the `notebooks/00_data_collection/` notebooks. Each source
below lists how to obtain it and its redistribution status. All analysis is at the
U.S. **Census Place** level, 2023 cross-section (multi-year where noted).

| # | Source | Used for | In repo? |
|---|--------|----------|----------|
| 1 | ACS bike/walk commute | Demand (bike mode share) | ✗ raw / ✓ derived |
| 2 | PeopleForBikes BNA | Infrastructure score | ✗ raw / ✓ derived |
| 3 | EPA EJScreen | Environmental-justice burden | ✗ raw / ✓ derived |
| 4 | Census TIGER | Geographic boundaries | ✗ |
| 5 | NOAA NCEI Normals | Climate controls | ✗ raw / ✓ derived |

---

### 1. ACS Bicycle/Walk Commute (demand)
- **Source**: U.S. Census Bureau, American Community Survey 1-year (Place ≥ 65k pop)
- **Tables**: B08006 (means of transportation), B08301
- **Years**: 2019, 2021, 2022, 2023 (2020 ACS 1-year not released — COVID)
- **Obtain**: Census API — set `CENSUS_API_KEY` (free: https://api.census.gov/data/key_signup.html)
- **Notebook**: `notebooks/00_data_collection/01_acs_bike_commute.ipynb`
- **Redistribution**: Public domain (U.S. government work).

### 2. PeopleForBikes BNA — City Ratings (infrastructure)
- **Source**: PeopleForBikes City Ratings (Bicycle Network Analysis)
- **Obtain**: https://cityratings.peopleforbikes.org (CSV download) or request `grace@peopleforbikes.org`
- **Files**: `data/raw/bna_2025.csv`, `data/raw/bna_historical_2018_2025.csv`
- **Notebook**: `notebooks/00_data_collection/02_bna_load.ipynb`
- **Redistribution**: © PeopleForBikes. **Raw scores not redistributed here** — download directly.

### 3. EPA EJScreen (environmental justice)
- **Source**: EPA EJScreen v2024 (block-group level)
- **Obtain**: Harvard Dataverse (doi:10.7910/DVN/RLR5AX) — `EJSCREEN_2024_BG.csv`
  (EPA FTP was discontinued Feb 2025)
- **Key vars**: `LOWINCPCT`, `PEOPCOLORPCT`, `P_DEMOGIDX_2`, `PM25`, `PTRAF`
- **Notebook**: `notebooks/00_data_collection/03_ejscreen_load.ipynb` (block group → place, area-weighted)
- **Redistribution**: Public (U.S. government work).

### 4. Census TIGER / Cartographic Boundaries (geometry)
- **Source**: Census TIGER/Line cartographic boundary files (2023)
- **Obtain**: https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html
  - `cb_2023_us_place_500k.zip`, `cb_2023_us_bg_500k.zip`, `cb_2023_us_state_500k.zip`
- **Store in**: `data/spatial/`
- **Redistribution**: Public domain.

### 5. NOAA NCEI Monthly Climate Normals 1991–2020 (climate controls)
- **Source**: NOAA NCEI Monthly Normals — **static files, no API key**
- **Obtain** (handled automatically by the notebook, cached in `data/raw/noaa_normals/`):
  - Inventory: `https://www.ncei.noaa.gov/data/normals-monthly/1991-2020/doc/inventory_30yr.txt`
  - Per-station: `https://www.ncei.noaa.gov/data/normals-monthly/1991-2020/access/{STATION_ID}.csv`
- **Vars**: `ann_tavg_f`, `winter_tavg_f`, `ann_precip_in`, `ann_snow_in`
- **Notebook**: `notebooks/00_data_collection/04_noaa_climate.ipynb`
  - Each city matched to its nearest **USW (first-order / airport-class)** station, which
    carries the full climate suite (CoCoRaHS/COOP stations are often precip-only).
- **Redistribution**: Public domain (U.S. government work).

---

## What *is* committed
- All analysis code (`notebooks/`, `src/`)
- All figures (`outputs/figures/`, PNG + one interactive HTML)
- Small derived result tables (`outputs/tables/`, CSV)

## What is **not** committed (see `.gitignore`)
- `data/raw/`, `data/processed/`, `data/spatial/` — raw + intermediate data
- `logs/` — run logs

To reproduce from scratch, obtain the sources above and run the
`00_data_collection` notebooks in order, then the paper notebooks.
