"""Step 5: integrate the cleaned layers (ZCTA-county overlap, road km per ZCTA and county)."""
import geopandas as gpd
import numpy as np
import pandas as pd

from config import (EQUAL_AREA, MIN_ROAD_KM, MIN_SHARE, PROCESSED, STATE_TO_REGION, STATES, TABLES,
                    ensure_dirs)


def road_km_by(roads, polys, id_col):
    hits = gpd.sjoin(roads, polys[[id_col, "geometry"]], predicate="intersects")
    poly_geoms = polys.geometry.loc[hits["index_right"]]
    pieces = hits.geometry.intersection(poly_geoms, align=False)
    edges = pieces.intersection(poly_geoms.boundary, align=False)

    edge_parts = gpd.GeoDataFrame({"road": hits.index.values}, geometry=edges.values, crs=roads.crs)
    listed = edge_parts.length.groupby(edge_parts["road"]).sum()
    distinct = edge_parts.dissolve("road").length
    share = (distinct / listed).where(listed > 0, 1.0)

    edge_len = edges.length.values
    km = (pieces.length.values - edge_len + edge_len * share.loc[hits.index].values) / 1000
    return pd.Series(km).groupby(hits[id_col].values).sum()


def main():
    ensure_dirs()
    zcta = gpd.read_parquet(PROCESSED / "zcta_clean.parquet")
    roads = gpd.read_parquet(PROCESSED / "roads_clean.parquet")
    counties = gpd.read_parquet(PROCESSED / "counties_clean.parquet")

    z = zcta[["ZCTA5CE20", "geometry"]].to_crs(EQUAL_AREA)
    c = counties[["GEOID", "STATEFP", "geometry"]].to_crs(EQUAL_AREA)
    r = roads[["LINEARID", "geometry"]].to_crs(EQUAL_AREA)

    z["zcta_area"] = z.area
    pairs = gpd.sjoin(z, c, predicate="intersects")
    overlap = pairs.geometry.intersection(c.geometry.loc[pairs["index_right"]], align=False).area
    pairs["share"] = overlap / pairs["zcta_area"]
    pairs = (pd.DataFrame(pairs.loc[pairs["share"] > 0, ["ZCTA5CE20", "GEOID", "STATEFP", "share"]])
             .rename(columns={"STATEFP": "county_statefp"})
             .reset_index(drop=True))
    kept = pairs[pairs["share"] >= MIN_SHARE]
    n_counties = kept.groupby("ZCTA5CE20")["GEOID"].nunique()

    zt = pd.DataFrame(zcta.drop(columns="geometry"))
    zt["n_counties"] = zt["ZCTA5CE20"].map(n_counties)
    zt["county_type"] = np.select([zt["n_counties"].eq(1), zt["n_counties"].ge(2)],
                                  ["single-county", "multi-county"], default="unassigned")
    zt["state"] = zt["STATEFP"].map(STATES)
    zt["region"] = zt["state"].map(STATE_TO_REGION)
    zt["land_km2"] = zt["ALAND20"] / 1e6
    zt["log2_land"] = np.log2(zt["land_km2"].clip(lower=0.01))
    zt["multi"] = (zt["county_type"] == "multi-county").astype(int)
    zt["road_km_raw"] = zt["ZCTA5CE20"].map(road_km_by(r, z, "ZCTA5CE20")).fillna(0)
    zt["road_km"] = zt["road_km_raw"].where(zt["road_km_raw"] >= MIN_ROAD_KM, 0)
    zt["road_density"] = zt["road_km"] / zt["land_km2"].replace(0, np.nan)

    ct = pd.DataFrame(counties.drop(columns="geometry"))
    ct["state"] = ct["STATEFP"].map(STATES)
    ct["region"] = ct["state"].map(STATE_TO_REGION)
    ct["land_km2"] = ct["ALAND"] / 1e6
    ct["road_km_raw"] = ct["GEOID"].map(road_km_by(r, c, "GEOID")).fillna(0)
    ct["road_km"] = ct["road_km_raw"].where(ct["road_km_raw"] >= MIN_ROAD_KM, 0)
    ct["road_density"] = ct["road_km"] / ct["land_km2"].replace(0, np.nan)

    pairs.to_csv(PROCESSED / "zcta_county_pairs.csv", index=False)
    zt.to_csv(PROCESSED / "zcta_integrated.csv", index=False)
    ct.to_csv(PROCESSED / "county_integrated.csv", index=False)

    def fragments(t):
        return int(((t["road_km_raw"] > 0) & (t["road_km_raw"] < MIN_ROAD_KM)).sum())

    log = pd.DataFrame([
        {"Join": "ZCTA ↔ county (area overlap)", "Operation": f"Ignore overlaps below {MIN_SHARE:.0%} of ZCTA area",
         "Quality issue addressed": "Accuracy: boundary slivers", "Affected": f"{len(pairs) - len(kept):,} pairs"},
        {"Join": "Roads ↔ ZCTA (line in polygon)", "Operation": f"Treat < {MIN_ROAD_KM} km of road as no road",
         "Quality issue addressed": "Accuracy: edge fragments", "Affected": f"{fragments(zt):,} ZCTAs"},
        {"Join": "Roads ↔ county (line in polygon)", "Operation": f"Treat < {MIN_ROAD_KM} km of road as no road",
         "Quality issue addressed": "Accuracy: edge fragments", "Affected": f"{fragments(ct):,} counties"},
    ])
    log.to_csv(TABLES / "integration_log.csv", index=False)
    print(log.to_string(index=False))
    print()
    print(zt["county_type"].value_counts().to_string())


if __name__ == "__main__":
    main()
