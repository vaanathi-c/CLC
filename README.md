**How Does Road Density Vary Across ZIP Codes in the United States?**

**Contributors**
Bharathi Chonachalam
Vaanathi Chonachalam
Joanne Lee
Lana Olabintan

**Summary**
Our project integrates three U.S. Census Bureau geographic datasets (ZIP Code Tabulation Areas, counties, and primary roads) to examine how primary road density varies across ZIP Code Tabulation Areas (ZCTAs) in the United States. We are also interested in whether that pattern differs between ZCTAs that fall entirely within one county and those that cross county lines. How do these two geographic systems relate, and where they do not line up, is the mismatch associated with differences in highway presence?
Our central research question is: How does primary road density differ across ZIP Code Tabulation Areas, and does that pattern change depending on whether a ZCTA lies within one county or crosses county lines? Our secondary research question is: Which counties and ZCTAs have the highest and lowest primary road density (km of road per km² of land)?
We were interested in this because, as students at the University of Illinois Urbana-Champaign, we travel often between Champaign and the Chicago metropolitan area, two places with very different transportation infrastructure. Studying how highway presence varies across communities is complicated by how geographic data is organized. Analysts often merge ZIP-code-level data with county-level records, but U.S. Postal Service ZIP codes are mail delivery routes rather than geographic areas. The Census Bureau's ZCTAs approximate them as polygons built from census blocks, each assigned to the ZIP code most common among its addresses. Because ZCTAs follow postal rather than administrative logic, they do not nest inside counties, and many cross county lines. Understanding how this boundary mismatch relates to primary road density clarifies both how highway infrastructure is distributed and the trade-offs of joining ZIP-level and county-level data.
Using the 2024 Census TIGER/Line files, we built an automated workflow that downloads and verifies the data, assesses its quality before and after integration, cleans it, links the three datasets spatially, and analyzes the result. We calculated primary road density for 32,022 ZCTAs in the 50 states and DC with at least 1 km² of land. About 28% of ZCTAs (9,402 of 33,642) cross county lines, counting a county only when it holds at least 1% of a ZCTA's area; most of these touch two counties and none touch more than six.
Single-county ZCTAs have a mean density of 0.231 km/km², about three times the 0.075 km/km² of multi-county ZCTAs. Among ZCTAs with a primary road, the median is 0.341 versus 0.134. Single-county ZCTAs are also slightly more likely to contain a primary road (36.1% vs. 31.2%). This raw gap appears in all four Census regions, widest in relative terms in the West and in absolute terms in the Northeast. However, multi-county ZCTAs tend to be much larger, and a regression that holds land area constant shrinks the multi-county effect from 0.156 to 0.031 km/km², so size explains about 80% of the gap. Once size is accounted for, the effect remains clearly negative only in the Midwest, is not significant in the Northeast or South, and is slightly positive in the West. Crossing county lines is therefore mostly a marker of larger, more rural ZCTAs rather than an independent predictor of lower highway density. The densest areas are urban: ZCTA 23651 in Virginia and New York County (Manhattan) rank highest.

**Data profile**

This project uses three datasets from the U.S. Census Bureau's 2024 TIGER/Line Shapefiles: ZIP Code Tabulation Areas (ZCTAs), primary roads, and counties. All three are distributed as zipped ESRI shapefiles, were downloaded on October 25, 2026, and share the same coordinate reference system. Together, they allow primary road density (km of primary road per km² of land) to be calculated for each ZCTA and compared between ZCTAs within a single county and those that cross county lines.

**File locations**

| Dataset | File | Location |
|---|---|---|
| ZCTAs | `tl_2024_us_zcta520.zip` (528.8 MB) | [Box folder](https://uofi.box.com/s/ll0sg9bazw20kjkbpf6w032nov3h8nh5), downloaded automatically to `data/raw/` by `scripts/acquire.py` |
| Counties | `tl_2024_us_county.zip` (83.9 MB) | [Box folder](https://uofi.box.com/s/ll0sg9bazw20kjkbpf6w032nov3h8nh5), downloaded automatically to `data/raw/` by `scripts/acquire.py` |
| Primary roads | `tl_2024_us_primaryroads.zip` (38.3 MB) | Committed to the repository: `data/raw/tl_2024_us_primaryroads.zip` |

The ZCTA and county files exceed GitHub's 50 MB limit, so they are stored on Box. SHA-256 checksums for all three files are in `checksums.sha256` and are verified on every run. A profile of all three files is in `outputs/tables/profile.csv`, and every column of the derived tables is described in `data_dictionary.md`.

**ZCTA dataset**

**Source.** *TIGER/Line Shapefile, 2024, Nation, U.S., 2020 Census 5-Digit ZIP Code Tabulation Area (ZCTA5)* (`tl_2024_us_zcta520.zip`), from [data.gov](https://catalog.data.gov/dataset/tiger-line-shapefile-2024-nation-u-s-2020-census-5-digit-zip-code-tabulation-area-zcta5). Although released in 2024, the boundaries are those delineated after the 2020 Census. ZCTAs are generalized representations of USPS ZIP Code service areas: the Census Bureau builds them by assigning each census block to the ZIP code most frequently used by addresses in that block. A ZCTA may therefore not match its ZIP code exactly, and some ZIP codes have no ZCTA at all.

**Structure.** 33,791 rows, one per ZCTA, stored as Polygon or MultiPolygon geometries, with 10 attribute columns. It is the largest of the three files: 528.8 MB compressed and 822.2 MB for the `.shp` geometry file, while the attribute table (`.dbf`) is only 2.8 MB. The CRS is NAD83 (EPSG:4269), with coordinates in decimal degrees.

**Content.** The columns used are:

- `ZCTA5CE20`: the five-digit ZCTA code, used as the unique identifier
- `ALAND20`: land area in square meters, converted to km² and used as the denominator of road density
- `AWATER20`: water area in square meters
- `INTPTLAT20` and `INTPTLON20`: latitude and longitude of the ZCTA's internal point, used to assign each ZCTA to a state
- `GEOID20`, `GEOIDFQ20`, `CLASSFP20`, `MTFCC20`, `FUNCSTAT20`: identifier and classification fields that were inspected but not used

**Characteristics.** The dataset has no missing values and no invalid or empty geometries. It covers the 50 states, DC, and U.S. territories. Because the layer has no state column, each ZCTA was assigned a state by locating its internal point within a county polygon. After restricting the scope to the 50 states and DC, 33,642 ZCTAs remained.

**Primary roads dataset**

**Source.** *TIGER/Line Shapefile, 2024, Nation, U.S., Primary Roads* (`tl_2024_us_primaryroads.zip`), from [data.gov](https://catalog.data.gov/dataset/tiger-line-shapefile-2024-nation-u-s-primary-roads). The Census Bureau defines primary roads (feature class S1100) as generally divided, limited-access highways that belong to the Interstate Highway System or are under state management, distinguished by interchanges and ramp access; some toll highways are included. This explains why state highways appear alongside interstates.

**Structure.** 17,522 rows, each a road segment stored as a LineString, with 4 attribute columns. It is the smallest dataset (38.3 MB zipped, 58.3 MB `.shp`) and uses the same NAD83 (EPSG:4269) CRS.

**Content.**

- `LINEARID`: unique identifier of the linear feature
- `FULLNAME`: full road name (e.g., "State Hwy 42")
- `RTTYP`: route type code (`I` Interstate, `U` U.S., `S` State, `C` County, `M` Common name, `O` Other)
- `MTFCC`: Census feature class code (`S1100` for primary roads)

The dataset has no attributes for traffic volume, lane count, or road width, and no length attribute; road length is calculated from the geometry.

**Characteristics.** No missing values and no invalid or empty geometries. Segments were kept if they intersected a county in the 50 states and DC, leaving 17,273 of 17,522. A segment may cross several ZCTAs, so segments were cut at ZCTA boundaries before measuring. The most important feature of this dataset is what it excludes: local streets, county roads, and secondary highways. Only about a third of ZCTAs (34.7%) contain any primary road, so the dataset is best understood as measuring highway presence rather than the density of the whole road network.

**Counties dataset**

**Source.** *TIGER/Line Shapefile, 2024, Nation, U.S., County and Equivalent Entities* (`tl_2024_us_county.zip`), from [data.gov](https://catalog.data.gov/dataset/tiger-line-shapefile-2024-nation-u-s-county-and-equivalent-entities). It contains the boundaries of counties and county equivalents (for example, Louisiana parishes and Virginia's independent cities) as of January 1, 2024.

**Structure.** 3,235 rows, one per county or equivalent, stored as Polygon or MultiPolygon, with 18 attribute columns. It is 83.9 MB zipped and 132.2 MB as `.shp`, in the same NAD83 (EPSG:4269) CRS.

**Content.** The columns used are:

- `GEOID`: the five-digit county FIPS code (state and county combined)
- `STATEFP`: the state FIPS code, used for scope filtering and for assigning ZCTAs to states
- `NAMELSAD`: the full county name with its legal/statistical description (e.g., "Cook County")
- `ALAND`: land area in square meters, the denominator of county road density

**Characteristics.** This is the only dataset with missing values: 6,310 empty cells, all in three metropolitan-area columns (`CSAFP` 1,894, `CBSAFP` 1,320, `METDIVFP` 3,096). These are missing by design, since counties outside a combined or core-based statistical area have no code. None of these columns were used. All geometries were valid. Restricting the scope to the 50 states and DC dropped 91 counties, leaving 3,144.

**How the datasets relate to the research questions**

- **ZCTAs** are the unit of analysis. They provide the areas being compared and the land area used as the denominator of road density.
- **Primary roads** provide the numerator. Road segments are cut at ZCTA boundaries and their lengths summed in kilometers.
- **Counties** provide the single- versus multi-county classification. Each ZCTA was intersected with the county polygons, and a county was counted only if it covered at least 1% of the ZCTA's area. This gives 24,240 single-county and 9,402 multi-county ZCTAs. Counties are also ranked by road density for the secondary question.

The datasets share no common attribute key, so they are linked spatially; the linkage table is `data/processed/zcta_county_pairs.csv`. Because latitude and longitude degrees are not a consistent unit of distance, all three layers were reprojected to NAD83 / Conus Albers (EPSG:5070), an equal-area projection measured in meters. This projection is designed for the lower 48 states, so lengths and areas in Alaska and Hawaii are somewhat distorted.

**Storage and organization**

```
├── data/
│   ├── raw/            source zip files (roads committed; ZCTA and county from Box)
│   └── processed/      cleaned GeoParquet layers and integrated CSV tables
├── outputs/
│   ├── tables/         quality assessments, logs, summaries, regression, rankings
│   └── figures/        maps and chart (PNG)
├── scripts/            one script per workflow step, plus config.py
├── run_all.sh          runs the whole workflow
```

Raw inputs are kept unchanged as zipped shapefiles. Intermediate spatial layers are stored as GeoParquet, a compact columnar format that preserves geometry and data types; integrated and output tables are CSV so they can be read without GIS software. Large regenerated files (`*.parquet`) are excluded from Git through `.gitignore`. Codes such as ZCTAs and FIPS codes are stored as text to keep leading zeros.

**Data lifecycle**

The project follows the USGS Science Data Lifecycle Model: **plan** (research questions and dataset selection), **acquire** (`acquire.py`, with checksums), **process** (profiling, quality assessment, cleaning, and integration), **analyze** (`analyze.py`, `visualize.py`), **preserve** (Box copies of the exact input files, checksums, and pinned package versions), and **publish/share** (this repository, its metadata, and the `final-project` release). Its cross-cutting activities, describing data, managing quality, and backing up, appear as the data dictionary, the two quality assessments, and the Box copies.

**Ethical and legal constraints**

The TIGER/Line files are not copyrighted and have no access constraints, but the Census Bureau's terms of use **require** that it be acknowledged as the source ([Census citation guidance](https://www.census.gov/about/policies/citation.html)). We redistribute the files unchanged and credit the Census Bureau here and in `DATA_LICENSE.md`. Our code is released under the MIT License and our derived data under CC BY 4.0. The files contain only geographic boundaries and road features, with no individual-level or personally identifiable information, so privacy and consent concerns are minimal.

Ethical considerations in interpreting the data:

- **ZCTAs are not ZIP codes.** Treating them as identical could lead to wrong conclusions about specific addresses or communities.
- **Primary roads measure highway presence, not access or quality.** A ZCTA without a primary road is not necessarily poorly connected, and low density should not be read as neglect or disadvantage; doing so risks mischaracterizing rural or lower-income communities.
- **Boundaries change over time.** The results describe 2020 ZCTA and 2024 county geography and may not hold for other years.
- **Aggregation hides variation.** Density is averaged over a whole ZCTA, even if its roads are concentrated in one corner.
- **Boundaries are statistical, not legal.** The Census Bureau notes that TIGER/Line boundaries are for statistical purposes and are not legal land descriptions.

**Data quality**

We assessed quality twice: on the raw files before integration (scripts/assess_quality.py → quality_pre_integration.csv) and on the joined data after integration (scripts/assess_integration.py → quality_post_integration.csv). Both cover accuracy, completeness, timeliness, and consistency.

**Pre-integration assessment**

Accuracy: All three datasets come from the same authoritative source, the U.S. Census Bureau. Because the analysis depends on spatial intersections, we checked every layer for invalid and empty geometries, which could cause wrong overlaps or failed operations; none were found. Valid geometry does not guarantee real-world accuracy, though: the Census metadata warns that coordinates are less precise than their six decimal places suggest, so separately drawn layers may not align exactly. We flagged this because tiny misalignments could create sliver overlaps between ZCTAs and counties and short road fragments along boundaries, both of which we handle during integration.

Completeness: Row counts match the counts in the Census metadata (33,791 ZCTAs, 3,235 counties). The ZCTA and roads files have no missing values. The county file has 6,310 missing values in three metropolitan-area columns (CSAFP, CBSAFP, METDIVFP); these are missing by design because not every county belongs to a statistical area, and none are needed for our analysis. The ZCTA layer also lacks a state code, which we derive during cleaning.

Timeliness: Our original datasets came from different years (2022 ZCTAs, 2023 roads, a "current" county file). Midway through the project, they became unavailable on data.gov, and we replaced all three with the 2024 TIGER/Line releases, which removed the year mismatch. One difference remains: the ZCTA boundaries are still those drawn after the 2020 Census, while county boundaries are as of January 1, 2024. Our results therefore describe these specific vintages, which is appropriate because we study spatial patterns rather than change over time.

Consistency: All three files are ESRI shapefiles in NAD83 (EPSG:4269), with no duplicate identifiers. Two formatting issues were found: the internal-point coordinates are stored as text in both the ZCTA and county files, and the ZCTA and FIPS codes must stay as text to preserve leading zeros (all codes are five characters, so none have been lost). The datasets also differ in geometry type (polygons versus lines) and share no attribute key, so they must be integrated spatially.

Feasibility of integration: Integration is feasible because all three layers share one coordinate system, use valid geometries, and cover the same territory, and because ZCTA and county polygons are both built from census blocks, so their boundaries should largely coincide.

**Post-integration assessment**

Accuracy: All 46,937 ZCTA–county overlap shares fall between 0 and 1, and for 100% of ZCTAs the shares sum to between 0.99 and 1.01, so every ZCTA's area is fully and exactly accounted for by counties. 1,438 overlaps (3%) were slivers below the 1% threshold, confirming that the threshold was needed. 252 ZCTAs and 3 counties had only a fragment of road (under 0.5 km) grazing an edge.

Completeness: All 33,642 ZCTAs were assigned to at least one county, a state, and a region. 98.3% of primary road length (305,638 of 311,005 km) lies inside some ZCTA; the rest runs through land with no ZCTA, such as deserts and national forests.

Consistency: This check found a real error. In the first run, the road length inside ZCTAs (333,981 km) exceeded the length inside counties (311,205 km), which is impossible if each kilometer is counted once. Census blocks, and therefore ZCTAs, often have roads as their boundaries, so a highway running exactly along the line between two ZCTAs was counted in both. After the fix described under Data cleaning, ZCTA road length no longer exceeds county road length. In addition, the state assigned from each ZCTA's internal point matches the state of its largest-overlap county for 99.99% of ZCTAs, and 119 ZCTAs cross a state line.

Timeliness: Despite the 2020 versus 2024 vintages, 0 ZCTAs are left uncovered by the 2024 county boundaries.
Together, these checks show that the integration is reasonably successful: area is conserved, every ZCTA is linked, the two independent state assignments agree, and road length is no longer double-counted.

**Data cleaning**

Each operation is recorded in outputs/tables/cleaning_log.csv (from scripts/clean.py) or outputs/tables/integration_log.csv (from scripts/integrate.py), with the quality issue it addresses.

Invalid and empty geometries (accuracy): Invalid geometries, such as self-intersecting polygons, can make spatial operations fail or return wrong areas. The workflow drops empty geometries and repairs invalid ones with GeoPandas' make_valid(). None were found among the 33,791 ZCTA, 17,522 road, and 3,235 county features, so nothing was repaired or removed, but the step remains as a safeguard and confirms that later steps start from valid inputs.

Coordinates stored as text (consistency): The internal-point latitude and longitude fields were converted from text to numbers in both the ZCTA and county layers, so they can be used to build point geometries.

Unused, mostly empty columns (completeness): The three metropolitan-area columns in the county file were dropped, since they are mostly empty by design and not used.

Missing state code (completeness): Each ZCTA was assigned the state of the county containing its internal point. All ZCTAs received a state, and the post-integration check confirmed this agrees with the largest-overlap county 99.99% of the time.

Geographic scope: The national files include U.S. territories outside our study area. We kept the 50 states and DC (retaining Alaska and Hawaii) and dropped territories by FIPS code (60, 66, 69, 72, 78): 149 ZCTAs, 91 counties, and 249 road segments touching no in-scope county.

Sliver overlaps (accuracy): A raw intersection registers tiny overlaps where county and ZCTA boundaries differ slightly. Counting them would mislabel single-county ZCTAs as multi-county and distort our main comparison. A county is counted only when it holds at least 1% of the ZCTA's area (measured in EPSG:5070). This excluded 1,438 sliver pairs and produced 9,402 multi-county ZCTAs (about 28%). The trade-off is that a very small but genuine overlap may be ignored.

Road fragments on edges (accuracy): Where a highway only grazes a ZCTA's edge, the clipped length can be a few meters. Less than 0.5 km of primary road in an area is treated as no road, which affected 252 ZCTAs and 3 counties and keeps meaningless fragments out of the "lowest density" rankings.

Double-counted boundary roads (accuracy and consistency): The post-integration assessment showed that roads running along a shared ZCTA boundary were counted in every ZCTA sharing it. We now split the length of each boundary stretch equally among the areas that share it (half each for two neighbors), while a stretch on an edge with no neighbor keeps its full length. The same rule is applied to counties.

Very small ZCTAs (accuracy of the density measure): Density divides road length by land area, so a tiny ZCTA with one highway produces extreme values that dominate rankings and inflate averages. ZCTAs with less than 1 km² of land were excluded from the density analysis, leaving 32,022. Using land rather than total area also keeps water from lowering the density of coastal ZCTAs. The trade-off is that some very small urban ZCTAs are not represented.

ZCTAs without primary roads: Most ZCTAs contain no primary road. These zeros are real observations, not missing data, so they are kept. We report both the mean over all ZCTAs and the median among ZCTAs with a road, which separates how often a road is present from how dense the roads are where they exist.
