# Data License

This repository contains two kinds of data, under different terms.

## 1. Source data: U.S. Census Bureau TIGER/Line Shapefiles (2024)

Files: `tl_2024_us_zcta520.zip`, `tl_2024_us_primaryroads.zip`, `tl_2024_us_county.zip`
(stored in `data/raw/` or downloaded from Box by `scripts/acquire.py`).

The Census Bureau's metadata for these files states:

- **Access constraints:** none.
- **Use constraints:** TIGER/Line Shapefile products are not copyrighted. They are free to use in a product or publication, but **the U.S. Census Bureau must be acknowledged as the source**. TIGER/Line and Census TIGER are registered trademarks of the U.S. Census Bureau.
- The boundaries are for statistical data collection and tabulation only. They are not legal land descriptions and do not determine jurisdictional authority or ownership.

We redistribute these files unchanged and acknowledge the source here and in the README.

**Source:** U.S. Census Bureau, 2024 TIGER/Line Shapefiles,
https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html

## 2. Data created by this project

All derived data in `data/processed/` and `outputs/` (integrated tables, quality assessments, cleaning and integration logs, summary statistics, regression results, rankings and figures) are licensed under the
**Creative Commons Attribution 4.0 International License (CC BY 4.0)**: https://creativecommons.org/licenses/by/4.0/

You may share and adapt them for any purpose, provided you credit this project and the U.S. Census Bureau as the original data source.

## 3. Software

The code in this repository (`scripts/`, `run_all.sh`) is licensed under the MIT License. See [LICENSE](LICENSE).
