# Data Dictionary

Describes every table produced by the workflow (`bash run_all.sh`). Codes such as ZCTA, GEOID and STATEFP are stored as **text** so leading zeros are kept (e.g. ZCTA `02122`, state `06`). Areas and lengths are computed in EPSG:5070 (Albers equal-area); land areas come from the Census `ALAND` fields.

**Parameters** (set in [`scripts/config.py`](scripts/config.py)):

| Parameter | Value | Meaning |
|---|---|---|
| `SCOPE` | `50_states_dc` | Study area: the 50 states and DC (territories excluded) |
| `MIN_SHARE` | 0.01 | A county counts for a ZCTA only if it holds at least 1% of the ZCTA's area |
| `MIN_ROAD_KM` | 0.5 | Less than 0.5 km of primary road in an area is treated as an edge fragment (no road) |
| `MIN_KM2` | 1 | ZCTAs with less than 1 km² of land are excluded from the density analysis |

---

## 1. `data/processed/zcta_integrated.csv`

One row per ZCTA in the study area (33,642 rows). Produced by [`scripts/integrate.py`](scripts/integrate.py).

| Column | Type | Units | Description |
|---|---|---|---|
| `ZCTA5CE20` | text | – | 5-digit ZIP Code Tabulation Area code (2020 Census). Primary key |
| `GEOID20` | text | – | Census geographic identifier for the ZCTA (same as `ZCTA5CE20`) |
| `GEOIDFQ20` | text | – | Fully qualified Census GEOID |
| `CLASSFP20` | text | – | Census class code (`B5` = ZCTA) |
| `MTFCC20` | text | – | MAF/TIGER feature class code (`G6350` = ZCTA) |
| `FUNCSTAT20` | text | – | Functional status (`S` = statistical entity) |
| `ALAND20` | integer | m² | Land area |
| `AWATER20` | integer | m² | Water area |
| `INTPTLAT20` | decimal | degrees | Latitude of the ZCTA's internal point (converted from text) |
| `INTPTLON20` | decimal | degrees | Longitude of the ZCTA's internal point (converted from text) |
| `STATEFP` | text | – | 2-digit state FIPS code, from the county containing the internal point |
| `n_counties` | integer | count | Number of counties holding at least `MIN_SHARE` of the ZCTA's area |
| `county_type` | text | – | `single-county` (1 county), `multi-county` (2+), or `unassigned` (none) |
| `state` | text | – | 2-letter state abbreviation |
| `region` | text | – | Census region: Northeast, Midwest, South or West |
| `land_km2` | decimal | km² | Land area (`ALAND20` / 1,000,000) |
| `log2_land` | decimal | log₂ km² | Base-2 log of land area (minimum 0.01 km²); regression control |
| `multi` | integer | 0/1 | 1 if `multi-county`, else 0; regression variable |
| `road_km_raw` | decimal | km | Primary road length inside the ZCTA before the edge-fragment rule. Road on a boundary shared by several ZCTAs is split equally between them |
| `road_km` | decimal | km | `road_km_raw`, set to 0 when below `MIN_ROAD_KM` |
| `road_density` | decimal | km/km² | `road_km` / `land_km2`. **Main outcome variable** |

## 2. `data/processed/county_integrated.csv`

One row per county or equivalent in the study area (3,144 rows). Produced by [`scripts/integrate.py`](scripts/integrate.py).

| Column | Type | Units | Description |
|---|---|---|---|
| `STATEFP` | text | – | 2-digit state FIPS code |
| `COUNTYFP` | text | – | 3-digit county FIPS code |
| `COUNTYNS` | text | – | ANSI feature code for the county |
| `GEOID` | text | – | 5-digit state + county FIPS code. Primary key |
| `GEOIDFQ` | text | – | Fully qualified Census GEOID |
| `NAME` | text | – | County name (e.g. `Cook`) |
| `NAMELSAD` | text | – | Name with legal/statistical description (e.g. `Cook County`) |
| `LSAD` | text | – | Legal/statistical area description code |
| `CLASSFP` | text | – | Census class code |
| `MTFCC` | text | – | MAF/TIGER feature class code (`G4020` = county) |
| `FUNCSTAT` | text | – | Functional status code |
| `ALAND` | integer | m² | Land area |
| `AWATER` | integer | m² | Water area |
| `INTPTLAT` | decimal | degrees | Latitude of the internal point (converted from text) |
| `INTPTLON` | decimal | degrees | Longitude of the internal point (converted from text) |
| `state` | text | – | 2-letter state abbreviation |
| `region` | text | – | Census region |
| `land_km2` | decimal | km² | Land area (`ALAND` / 1,000,000) |
| `road_km_raw` | decimal | km | Primary road length inside the county before the edge-fragment rule |
| `road_km` | decimal | km | `road_km_raw`, set to 0 when below `MIN_ROAD_KM` |
| `road_density` | decimal | km/km² | `road_km` / `land_km2` |

The metro-area columns `CSAFP`, `CBSAFP` and `METDIVFP` are dropped during cleaning (mostly missing and unused).

## 3. `data/processed/zcta_county_pairs.csv`

One row per ZCTA–county pair whose areas overlap (46,937 rows). This is the linkage table between the ZCTA and county datasets.

| Column | Type | Units | Description |
|---|---|---|---|
| `ZCTA5CE20` | text | – | ZCTA code (links to `zcta_integrated.csv`) |
| `GEOID` | text | – | County GEOID (links to `county_integrated.csv`) |
| `county_statefp` | text | – | State FIPS code of the county |
| `share` | decimal | 0–1 | Share of the ZCTA's total area lying inside the county. Pairs below `MIN_SHARE` are slivers and are not counted |

## 4. Cleaned spatial layers (`data/processed/*.parquet`)

`zcta_clean.parquet`, `counties_clean.parquet`, `roads_clean.parquet`: GeoParquet versions of the three Census layers after cleaning ([`scripts/clean.py`](scripts/clean.py)), in NAD83 (EPSG:4269). Columns are as in the source shapefiles, except: coordinates converted to numbers, `STATEFP` added to ZCTAs, metro-area columns dropped from counties. Regenerated by the workflow and not committed to Git because of their size.

Roads layer columns: `LINEARID` (text, linear feature ID), `FULLNAME` (text, road name), `RTTYP` (text, route type: `I` Interstate, `U` U.S., `S` State, `C` County, `M` Common name, `O` Other), `MTFCC` (text, `S1100` = primary road).

---

## 5. Output tables (`outputs/tables/`)

| File | Rows | Columns |
|---|---|---|
| `profile.csv` | One per attribute | One column per dataset: rows, shape type, column count and names, CRS, units, file sizes (MB) |
| `quality_pre_integration.csv` | One per check | `Dimension` (accuracy, completeness, timeliness, consistency), `Dataset`, `Check`, `Result`, `Issue` (yes/no) |
| `cleaning_log.csv` | One per operation | `Dataset`, `Operation`, `Quality issue addressed`, `Affected` (rows or columns changed) |
| `integration_log.csv` | One per join rule | `Join`, `Operation`, `Quality issue addressed`, `Affected` |
| `quality_post_integration.csv` | One per check | `Dimension`, `Join`, `Check`, `Result`, `Issue` (yes/no) |
| `summary_by_county_type.csv` | single-/multi-county | `ZCTAs`, `% with a primary road`, `Mean density (all)`, `Median density (if road)` (densities in km/km²) |
| `summary_by_region.csv` | region × county type | Same statistics as above |
| `summary_by_state.csv` | One per state | Same statistics, one column per statistic and county type (`statistic \| county type`) |
| `regression_overall.csv` | One per term | `coef`, `std_err` (HC1 robust), `p_value` for `road_density ~ multi + log2_land` |
| `regression_by_region.csv` | One per region | `n`, `Multi-county effect` (coefficient on `multi`), `p-value`, `R²` |
| `ranking_zcta_highest.csv` / `ranking_zcta_lowest.csv` | 10 | ZCTA, state, county type, land km², road km, road density. "Lowest" includes only ZCTAs with a primary road |
| `ranking_county_highest.csv` / `ranking_county_lowest.csv` | 10 | County name, state, land km², road km, road density. "Lowest" includes only counties with a primary road |

## 6. Figures (`outputs/figures/`)

| File | Description |
|---|---|
| `map_road_density.png` | Primary road density by ZCTA, lower 48 states and DC, in five classes (km/km²) |
| `map_county_type.png` | Single-county vs. multi-county ZCTAs, lower 48 states and DC |
| `chart_single_vs_multi.png` | Share of ZCTAs with a primary road, and median density among ZCTAs with a road, by county type and region |

White areas on both maps have no ZCTA (largely unpopulated land).
