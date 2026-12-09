"""Step 7: summary statistics, regression and rankings."""
import pandas as pd
import statsmodels.formula.api as smf

from config import PROCESSED, TABLES, analysis_sample, ensure_dirs, read_table

COLS = ["road_km", "road_density"]


def road_summary(g):
    has_road = g[g["road_km"] > 0]
    return pd.Series({
        "ZCTAs": len(g),
        "% with a primary road": round(100 * len(has_road) / len(g), 1),
        "Mean density (all)": round(g["road_density"].mean(), 3),
        "Median density (if road)": round(has_road["road_density"].median(), 3),
    })


def show(title, table):
    print(f"\n{title}\n{table.to_string()}")


def main():
    ensure_dirs()
    df = analysis_sample(read_table(PROCESSED / "zcta_integrated.csv"))
    cdf = read_table(PROCESSED / "county_integrated.csv")

    by_type = df.groupby("county_type")[COLS].apply(road_summary)
    by_region = df.groupby(["region", "county_type"])[COLS].apply(road_summary)
    by_state = df.groupby(["state", "county_type"])[COLS].apply(road_summary).unstack("county_type")
    by_state.columns = [f"{stat} | {ctype}" for stat, ctype in by_state.columns]
    by_type.to_csv(TABLES / "summary_by_county_type.csv")
    by_region.to_csv(TABLES / "summary_by_region.csv")
    by_state.to_csv(TABLES / "summary_by_state.csv")
    show("Summary by county type", by_type)
    show("Summary by region", by_region)

    model = smf.ols("road_density ~ multi + log2_land", data=df).fit(cov_type="HC1")
    overall = pd.DataFrame({"coef": model.params, "std_err": model.bse, "p_value": model.pvalues})
    overall.to_csv(TABLES / "regression_overall.csv")
    show(f"Regression: road_density ~ multi + log2_land (R² = {model.rsquared:.3f}, n = {int(model.nobs):,})",
         overall.round(4))

    rows = []
    for region, g in df.groupby("region"):
        m = smf.ols("road_density ~ multi + log2_land", data=g).fit(cov_type="HC1")
        rows.append({"Region": region, "n": int(m.nobs), "Multi-county effect": round(m.params["multi"], 4),
                     "p-value": round(m.pvalues["multi"], 4), "R²": round(m.rsquared, 3)})
    by_region_model = pd.DataFrame(rows).set_index("Region")
    by_region_model.to_csv(TABLES / "regression_by_region.csv")
    show("Regression by region", by_region_model)

    zcols = ["ZCTA5CE20", "state", "county_type", "land_km2", "road_km", "road_density"]
    ccols = ["NAMELSAD", "state", "land_km2", "road_km", "road_density"]
    rankings = {
        "zcta_highest": df.nlargest(10, "road_density")[zcols],
        "zcta_lowest": df[df["road_km"] > 0].nsmallest(10, "road_density")[zcols],
        "county_highest": cdf.nlargest(10, "road_density")[ccols],
        "county_lowest": cdf[cdf["road_km"] > 0].nsmallest(10, "road_density")[ccols],
    }
    for name, table in rankings.items():
        table.to_csv(TABLES / f"ranking_{name}.csv", index=False)
        show(f"Ranking: {name.replace('_', ' ')}", table.round(3))
    print(f"\nZCTAs with no primary road: {(df['road_km'] == 0).sum():,} of {len(df):,}")
    print(f"Counties with no primary road: {(cdf['road_km'] == 0).sum():,} of {len(cdf):,}")


if __name__ == "__main__":
    main()
