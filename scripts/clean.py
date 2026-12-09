"""Step 4: clean the raw layers and restrict them to the study area."""
import geopandas as gpd
import pandas as pd

from config import AK_HI, PROCESSED, SCOPE, TABLES, TERRITORIES, ensure_dirs, load_raw

log = []


def record(dataset, operation, issue, affected):
    log.append({"Dataset": dataset, "Operation": operation,
                "Quality issue addressed": issue, "Affected": affected})


def fix_geometries(gdf, name):
    empty = gdf.geometry.is_empty | gdf.geometry.isna()
    gdf = gdf[~empty].copy()
    invalid = ~gdf.is_valid
    gdf.loc[invalid, "geometry"] = gdf.loc[invalid].geometry.make_valid()
    record(name, "Drop empty geometries", "Accuracy: empty geometries", f"{int(empty.sum())} rows")
    record(name, "Repair invalid geometries (make_valid)", "Accuracy: invalid geometries",
           f"{int(invalid.sum())} rows")
    return gdf


def main():
    ensure_dirs()
    zcta = fix_geometries(load_raw("ZCTA"), "ZCTA")
    roads = fix_geometries(load_raw("Roads"), "Roads")
    counties = fix_geometries(load_raw("Counties"), "Counties")

    zcta[["INTPTLAT20", "INTPTLON20"]] = zcta[["INTPTLAT20", "INTPTLON20"]].astype(float)
    counties[["INTPTLAT", "INTPTLON"]] = counties[["INTPTLAT", "INTPTLON"]].astype(float)
    record("ZCTA", "Convert interior-point coordinates to numbers",
           "Consistency: coordinates stored as text", f"{len(zcta):,} rows")
    record("Counties", "Convert interior-point coordinates to numbers",
           "Consistency: coordinates stored as text", f"{len(counties):,} rows")

    metro = ["CSAFP", "CBSAFP", "METDIVFP"]
    counties = counties.drop(columns=metro)
    record("Counties", "Drop metro-area code columns (not used in analysis)",
           "Completeness: columns mostly missing", ", ".join(metro))

    drop = {"all": [], "50_states_dc": TERRITORIES, "contiguous": TERRITORIES + AK_HI}[SCOPE]

    points = gpd.GeoDataFrame(zcta[["ZCTA5CE20"]],
                              geometry=gpd.points_from_xy(zcta["INTPTLON20"], zcta["INTPTLAT20"]),
                              crs=zcta.crs)
    zcta_state = gpd.sjoin(points, counties[["STATEFP", "geometry"]], predicate="within")
    zcta = zcta.merge(zcta_state[["ZCTA5CE20", "STATEFP"]].drop_duplicates("ZCTA5CE20"),
                      on="ZCTA5CE20", how="left")
    no_state = zcta["STATEFP"].isna()
    out_of_scope = zcta["STATEFP"].isin(drop)
    zcta_f = zcta[~no_state & ~out_of_scope].copy()
    record("ZCTA", "Assign state from county containing interior point; drop ZCTAs with none",
           "Completeness: ZCTA layer has no state code", f"{int(no_state.sum())} rows dropped")
    record("ZCTA", f"Drop ZCTAs outside scope ({SCOPE})", "Scope: territories outside study area",
           f"{int(out_of_scope.sum())} rows dropped")

    counties_f = counties[~counties["STATEFP"].isin(drop)].copy()
    record("Counties", f"Drop counties outside scope ({SCOPE})", "Scope: territories outside study area",
           f"{len(counties) - len(counties_f)} rows dropped")

    road_ids = gpd.sjoin(roads, counties_f[["geometry"]], predicate="intersects")["LINEARID"].unique()
    roads_f = roads[roads["LINEARID"].isin(road_ids)].copy()
    record("Roads", "Drop segments touching no in-scope county", "Scope: territories outside study area",
           f"{len(roads) - len(roads_f)} rows dropped")

    zcta_f.to_parquet(PROCESSED / "zcta_clean.parquet")
    roads_f.to_parquet(PROCESSED / "roads_clean.parquet")
    counties_f.to_parquet(PROCESSED / "counties_clean.parquet")

    log_df = pd.DataFrame(log)
    log_df.to_csv(TABLES / "cleaning_log.csv", index=False)
    print(log_df.to_string(index=False))
    print(f"\nKept: {len(zcta_f):,} ZCTAs, {len(roads_f):,} road segments, {len(counties_f):,} counties")


if __name__ == "__main__":
    main()
