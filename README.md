# Infrastructure–Demand Gap in U.S. Bicycle Commuting

**A 3-paper analysis of where bicycle *infrastructure* and bicycle *demand* diverge across
U.S. cities — and who gets left behind.**

Ghangshin Lee · UC Irvine · Transportation research

Cities build bike networks, but ridership doesn't always follow. This project measures that
**infrastructure–demand gap** for ~280 U.S. cities by pairing PeopleForBikes' network score
(BNA) with ACS bicycle-commute mode share, then asks *where* the gap is largest, *why* it
arises, and *who* it falls on — using national data, spatial statistics, and environmental-
justice indicators.

```
gap_index = z(BNA infrastructure score) − z(bike mode share)     (standardized, per year)
  > 0  Infrastructure-Rich Underperformer   |   < 0  Demand Despite Barriers
```

---

## Headline results

| Paper | Question | Key finding |
|-------|----------|-------------|
| **1 — Descriptive** | *Where is the gap largest?* | The gap is **spatially clustered**, not random — Global Moran's I = **0.224** (p = 0.001). High-gap clusters in the Northeast corridor & Colorado; low-gap clusters in California. |
| **2 — Determinants** | *Why does the gap arise?* | **Infrastructure (BNA) dominates** bike commuting (standardized β ≈ **0.95**, ~4× any other driver). Winter temperature (+) and city size (−) also matter. OLS residuals are spatially autocorrelated → a **Spatial Error model** (λ = 0.225) is used. |
| **3 — Environmental Justice** | *Who gets left behind?* | A clean monotonic equity gradient: from least- to most-EJ-burdened quartile, infrastructure falls **−46%** and bike mode share is **3.2× lower** (1.33% → 0.42%). Burden concentrates in "Laggard" cities. |

**Sample**: 2,243 BNA-rated U.S. cities · 277 matched to ACS bike commute (2019–2023) ·
233 with full climate + EJ covariates (2023 cross-section).

**Extended analyses.** Multi-year **panel fixed-effects** reveal the BNA effect is *between-city*,
not within — a city raising its own score doesn't immediately raise ridership — while **LASSO**
keeps BNA the dominant predictor. A **temporal-equity** panel (2017–2025, ~2,500 cities) shows the
most-burdened communities stay lowest throughout, the gap never closing. **Quadrant transitions**
(2019→2023) show 59% of cities stay put and 41% move (e.g. Demand-Despite → Success).

---

## Selected figures

| 4-Quadrant classification (Paper 1) | Spatial clustering of the gap — LISA (Paper 1) |
|---|---|
| ![](outputs/figures/fig14_quadrant_map.png) | ![](outputs/figures/fig16_gap_lisa_map.png) |

| Determinants — standardized coefficients (Paper 2) | Equity gradient by EJ burden (Paper 3) |
|---|---|
| ![](outputs/figures/fig18_coef_plot.png) | ![](outputs/figures/fig19_ej_quartile_gradient.png) |

*(All figures in `outputs/figures/`; an interactive national choropleth is in
`fig07_choropleth_interactive.html`.)*

---

## Methods

- **Data integration** — Census Place–level panel joining ACS commute, PeopleForBikes BNA,
  EPA EJScreen (block-group → place, area-weighted), and NOAA climate normals.
- **Gap construct** — per-year z-scored BNA minus z-scored bike share; 4-quadrant
  classification on medians (`src/gap.py`).
- **Spatial statistics** — Global & Local Moran's I (LISA) on KNN (k=5) weights
  (`esda`, `libpysal`).
- **Spatial regression** — OLS with LM diagnostics → ML Spatial Lag / Error selected by
  robust Lagrange Multiplier tests (`spreg`).
- **Equity analysis** — Spearman correlations and EJ-burden quartile gradients of
  infrastructure, demand, and the gap.

---

## Repository layout

```
bike-ped-gap-series/
├── notebooks/
│   ├── 00_data_collection/   01 ACS · 02 BNA · 03 EJScreen · 04 NOAA climate
│   ├── 01_paper1_descriptive/  exploratory · choropleth · Moran's I · gap & quadrants · gap dynamics
│   ├── 02_paper2_modeling/     determinant spatial regression · panel FE + LASSO
│   └── 03_paper3_ej/           equity gradient · temporal equity (BNA change by EJ tier)
├── src/                gap.py · census.py · bna.py · spatial.py
├── outputs/
│   ├── figures/        fig01–fig21 (+ interactive HTML)
│   └── tables/         table1–table7 (CSV)
├── DATA.md             data sources + how to obtain (raw data not committed)
├── environment.yml · requirements.txt · LICENSE
```

## Reproduce

```bash
# 1. environment (geospatial stack installs cleanest via conda-forge)
conda env create -f environment.yml
conda activate bike-ped-gap
python -m ipykernel install --user --name bike-ped-gap

# 2. obtain raw data (see DATA.md) and set the Census key
export CENSUS_API_KEY="your_key_here"

# 3. run notebooks/00_data_collection/ in order (01→04),
#    then the paper notebooks under 01_/02_/03_.
```

**Data**: code, figures, and small result tables are committed; raw/licensed inputs are not —
see [`DATA.md`](DATA.md) for each source and how to obtain it.

## License

[MIT](LICENSE) © 2026 Ghangshin Lee
