"""Step 6: post-integration quality assessment of the joined data."""
import pandas as pd

from config import MIN_ROAD_KM, MIN_SHARE, PROCESSED, TABLES, ensure_dirs, read_table


def main():
    ensure_dirs()
    pairs = read_table(PROCESSED / "zcta_county_pairs.csv")
    zt = read_table(PROCESSED / "zcta_integrated.csv")
    ct = read_table(PROCESSED / "county_integrated.csv")
    checks = []

    def check(dimension, join, test, result, issue):
        checks.append({"Dimension": dimension, "Join": join, "Check": test,
                       "Result": result, "Issue": "yes" if issue else "no"})

    share_sum = pairs.groupby("ZCTA5CE20")["share"].sum().reindex(zt["ZCTA5CE20"], fill_value=0)
    kept = pairs[pairs["share"] >= MIN_SHARE]

    in_range = pairs["share"].between(0, 1 + 1e-6)
    check("Accuracy", "ZCTA ↔ county", "Overlap shares between 0 and 1",
          f"{in_range.mean():.1%} of {len(pairs):,} pairs", not in_range.all())
    matched = share_sum.between(0.99, 1.01)
    check("Accuracy", "ZCTA ↔ county", "ZCTA area fully matched to counties (shares sum to 0.99–1.01)",
          f"{matched.mean():.2%} of {len(zt):,} ZCTAs", matched.mean() < 0.99)
    check("Accuracy", "ZCTA ↔ county", f"Sliver overlaps below {MIN_SHARE:.0%} excluded",
          f"{len(pairs) - len(kept):,} of {len(pairs):,} pairs", False)
    n_frag = int(((zt["road_km_raw"] > 0) & (zt["road_km_raw"] < MIN_ROAD_KM)).sum())
    check("Accuracy", "Roads ↔ ZCTA", f"Edge fragments below {MIN_ROAD_KM} km treated as no road",
          f"{n_frag:,} ZCTAs", False)

    assigned = zt["county_type"].ne("unassigned")
    check("Completeness", "ZCTA ↔ county", "ZCTAs assigned to at least one county",
          f"{assigned.sum():,} of {len(zt):,}", not assigned.all())
    has_region = zt["region"].notna()
    check("Completeness", "ZCTA ↔ state", "ZCTAs with a state and region",
          f"{has_region.sum():,} of {len(zt):,}", not has_region.all())
    zcta_km, county_km = zt["road_km_raw"].sum(), ct["road_km_raw"].sum()
    check("Completeness", "Roads ↔ ZCTA", "Primary road km lying inside some ZCTA",
          f"{zcta_km:,.0f} of {county_km:,.0f} km ({zcta_km / county_km:.1%})", zcta_km / county_km < 0.95)

    largest = pairs.loc[pairs.groupby("ZCTA5CE20")["share"].idxmax(), ["ZCTA5CE20", "county_statefp"]]
    compared = zt[["ZCTA5CE20", "STATEFP"]].merge(largest, on="ZCTA5CE20", how="inner")
    agree = compared["STATEFP"].eq(compared["county_statefp"])
    check("Consistency", "ZCTA ↔ state", "Interior-point state matches state of largest-overlap county",
          f"{agree.mean():.2%} of {len(compared):,} ZCTAs", agree.mean() < 0.99)
    cross_state = int(kept.groupby("ZCTA5CE20")["county_statefp"].nunique().gt(1).sum())
    check("Consistency", "ZCTA ↔ county", "ZCTAs whose counties lie in more than one state",
          f"{cross_state:,} ZCTAs", False)
    check("Consistency", "Roads ↔ ZCTA/county", "Road km inside ZCTAs does not exceed road km inside counties",
          bool(zcta_km <= county_km * 1.001), zcta_km > county_km * 1.001)

    not_covered = int((share_sum < 0.99).sum())
    check("Timeliness", "ZCTA ↔ county", "2020 ZCTAs not fully covered by 2024 county boundaries",
          f"{not_covered:,} ZCTAs", not_covered > 0)

    quality = pd.DataFrame(checks)
    quality.to_csv(TABLES / "quality_post_integration.csv", index=False)
    print(quality.to_string(index=False))


if __name__ == "__main__":
    main()
