"""Step 8: maps and chart comparing single- and multi-county ZCTAs."""
import matplotlib

matplotlib.use("Agg")

import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

from config import AK_HI, EQUAL_AREA, FIGURES, PROCESSED, analysis_sample, ensure_dirs, read_table

BLUE, ORANGE = "#257de0", "#f47230"
NO_ROAD = "#e7e7e7"
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
ORDER = ["Northeast", "Midwest", "South", "West"]
COLS = ["road_km", "road_density"]


def save(fig, name):
    fig.savefig(FIGURES / name, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved outputs/figures/{name}")


def map_density(mapz, states):
    bins = [0, 0.1, 0.25, 0.5, 1, np.inf]
    labels = ["0–0.1", "0.1–0.25", "0.25–0.5", "0.5–1", "> 1"]
    ramp = ["#84b9f3", "#519ced", "#2370cd", "#1757ac", "#0e3d7e"]
    classes = pd.cut(mapz["road_density"], bins, labels=labels)

    fig, ax = plt.subplots(figsize=(12, 7.5))
    mapz[classes.isna()].plot(ax=ax, color=NO_ROAD, linewidth=0)
    for lab, col in zip(labels, ramp):
        mapz[classes == lab].plot(ax=ax, color=col, linewidth=0)
    states.boundary.plot(ax=ax, color="white", linewidth=0.7)
    handles = [Patch(color=NO_ROAD, label="No primary road")] + \
              [Patch(color=col, label=lab) for lab, col in zip(labels, ramp)]
    ax.legend(handles=handles, title="Road km per km² of land", loc="lower left", frameon=False)
    ax.set_title("Primary road density by ZCTA, 2024", loc="left", fontsize=14)
    ax.set_axis_off()
    save(fig, "map_road_density.png")


def map_county_type(mapz, states):
    fig, ax = plt.subplots(figsize=(12, 7.5))
    mapz[mapz["county_type"] == "single-county"].plot(ax=ax, color=BLUE, linewidth=0)
    mapz[mapz["county_type"] == "multi-county"].plot(ax=ax, color=ORANGE, linewidth=0)
    states.boundary.plot(ax=ax, color="white", linewidth=0.7)
    ax.legend(handles=[Patch(color=BLUE, label="Single-county"), Patch(color=ORANGE, label="Multi-county")],
              loc="lower left", frameon=False)
    ax.set_title("ZCTAs that lie within one county vs. cross county lines", loc="left", fontsize=14)
    ax.set_axis_off()
    save(fig, "map_county_type.png")


def grouped_bars(ax, table, title, fmt):
    x, w = np.arange(len(table)), 0.38
    for i, (col, color) in enumerate([("single-county", BLUE), ("multi-county", ORANGE)]):
        bars = ax.bar(x + (i - 0.5) * w, table[col], width=w, color=color, edgecolor="white", linewidth=2)
        ax.bar_label(bars, labels=[fmt(v) for v in table[col]], padding=3, fontsize=9, color=INK)
    ax.set_xticks(x, table.index)
    ax.set_title(title, loc="left", fontsize=12)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(left=False)


def chart_single_vs_multi(df):
    def region_table(func):
        t = df.groupby(["region", "county_type"])[COLS].apply(func).unstack().reindex(ORDER)
        t.loc["All regions"] = df.groupby("county_type")[COLS].apply(func)
        return t.reindex(["All regions"] + ORDER)

    pct_road = region_table(lambda x: 100 * (x["road_km"] > 0).mean())
    med_density = region_table(lambda x: x.loc[x["road_km"] > 0, "road_density"].median())

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    grouped_bars(axes[0], pct_road, "Share of ZCTAs with a primary road (%)", lambda v: f"{v:.0f}%")
    grouped_bars(axes[1], med_density, "Median road density, ZCTAs with a road (km/km²)", lambda v: f"{v:.2f}")
    fig.legend(handles=[Patch(color=BLUE, label="Single-county"), Patch(color=ORANGE, label="Multi-county")],
               loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.04))
    fig.tight_layout()
    save(fig, "chart_single_vs_multi.png")


def main():
    ensure_dirs()
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
                         "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": "#c2c2c2"})
    zt = read_table(PROCESSED / "zcta_integrated.csv")
    df = analysis_sample(zt)

    zcta = gpd.read_parquet(PROCESSED / "zcta_clean.parquet")
    counties = gpd.read_parquet(PROCESSED / "counties_clean.parquet")

    mapz = (zcta.loc[~zcta["STATEFP"].isin(AK_HI), ["ZCTA5CE20", "geometry"]]
            .merge(zt[["ZCTA5CE20", "county_type"]], on="ZCTA5CE20", how="left")
            .merge(df[["ZCTA5CE20", "road_density"]], on="ZCTA5CE20", how="left")
            .to_crs(EQUAL_AREA))
    mapz["geometry"] = mapz.geometry.simplify(500)
    states = counties[~counties["STATEFP"].isin(AK_HI)].dissolve("STATEFP")[["geometry"]].to_crs(EQUAL_AREA)
    states["geometry"] = states.geometry.simplify(500)

    map_density(mapz, states)
    map_county_type(mapz, states)
    chart_single_vs_multi(df)


if __name__ == "__main__":
    main()
