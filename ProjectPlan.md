**Overview**: Our team will be looking through the three datasets (zip code, roads, and county) underneath. The goal of this project is to examine how primary road density varies across ZIP Code Tabulation Areas (ZCTAs) in the United States, and whether that pattern differs for ZCTAs that fall entirely within one county versus those that cross county lines. Due to the fact that ZIP-level and county-level data are often joined in practice, we want to understand how these two boundary systems relate and whether the mismatch between them is associated with differences in highway access. The central question is: How does primary road density differ across ZIP Code Tabulation Areas, and does that pattern change depending on whether a ZCTA lies within one county or crosses county lines?
Our project will focus on data acquisition, quality assessment, cleaning, integration, and analysis. First, we will download three TIGER/Line shapefiles containing ZCTA boundaries, primary road networks, and county boundaries. We will assess data quality by identifying missing geographic information, duplicate records, inconsistent coordinate reference systems, and potential boundary discrepancies. Based on these findings, we will clean and standardize the datasets to ensure compatibility.
Next, we will integrate the datasets by geographic intersections, and then we will focus on our main research question for the remainder of our analysis.

**Team & Roles:**
Each team member will be analyzing all three datasets so that we can all share our opinions on the datasets. More specifically, each member of the team will be doing the following:
Bharathi: Data Acquisition – Download datasets, review metadata, and document data sources and formats.
Joanne: Data Quality Assessment – Identify missing values, duplicates, inconsistent geographic information, and other quality issues.
Lana: Data Cleaning and Integration –  Standardize datasets, resolve identified quality issues, and implement spatial joins.
Vaanathi: Analysis and Documentation –  Calculate road coverage metrics, create visualizations, and compile the final project documentation.


**Research Questions:**

Primary Research Question: How does primary road density differ across ZIP Code Tabulation Areas, and does that pattern change depending on whether a ZCTA lies within one county or crosses county lines?

Secondary Research Question: Which counties and ZCTAs have the highest and lowest primary road density, measured as road length per unit of geographic area?


**Datasets:**
We chose the following three datasets for our research project: (1) ZIP Code Tabulation Areas (ZCTAs), (2) Primary Roads, (3) Counties. 

https://catalog.data.gov/?sort=popularity&q=&sort=popularity&spatial_filter=&org_slug=census (website link)

TIGER/Line Shapefile, 2022, Nation, U.S., 2020 Census 5-Digit ZIP Code Tabulation Area (ZCTA5) 

TIGER/Line Shapefile, 2023, Nation, U.S., Primary Roads 

TIGER/Line Shapefile, Current, Nation, U.S., County and Equivalent Entities 


**Timeline:** The detailed plan is the following (the “week” are the due dates, the tasks are presented along with the people responsible for completing the tasks.
Week 8: Confirm the research question, create a project folder and documentation log (All members)
Week 9: Download the datasets, review attributes, coordinate systems, and file sizes, and note the different data years (Vaanathi)
Week 10: Fix invalid geometries, decide how to filter U.S. territories (e.g., Alaska) (Lana)
Week 11: Perform intersection between ZCTA boundaries and county polygons to categorize ZCTAs into single county or multi-county (Joanne)
Week 12: Conduct summary statistics and fit a simple regression model and break down results by state and region (Bharathi)
Week 13: Build maps of road density and charts comparing single vs. multi-county ZCTAs (Vaanathi & Lana)
Week 14: Draft the report covering the methods, results, limitations, and possible extensions (Joanne & Bharathi)
Week 15: Proofread, make sure results are reproducible, and submit final report (All Members)

**Constraints:**
Differences in dataset years: The ZCTA dataset is based on 2020 Census geography and was published as a 2022 shapefile, while the road dataset is from 2023 and the county dataset is labeled current. Geographic boundaries may differ between releases, which requires standardization.
Data volume and processing complexity: Nationwide geographic datasets may require significant processing time and memory. We may limit the geographic scope or process the data in smaller geographic subsets if necessary.
Data quality: Missing attributes, duplicate features, invalid geometries, and inconsistent coordinate reference systems may complicate integration. We will document identified issues, apply appropriate cleaning methods, and validate the resulting datasets.

**Gaps:**
Data mismatch: We identified that the ZCTAs dataset is from 2022, the Primary Roads dataset is from 2023, and the County dataset is the “current” release all have varying time frames. We need to decide how to fix our dataset time frame to a specific year to all match one year. Input needed: whether a 1 or 2 year mismatch is acceptable for the project.
 Definition of Primary Roads: The Primary Roads dataset covers only major limited-access highways, predominantly interstates, and happens to leave out most U.S. and state highways and all local roads. A ZCTA with zero primary-road density may still have good road access, so the results reflect highway access only. Input needed: a decision on whether to document this as a limitation or add the Primary and Secondary dataset for a broader picture.
Geographic Scope: We have not yet decided how to handle Alaska, Hawaii, Puerto Rico and other territories. Each needs a different projection for accurate measurement, and their road networks differ greatly from the mainland U.S. Input needed: whether to limit the analysis to the contiguous 48 states or include or all areas.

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


