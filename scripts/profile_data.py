"""Step 2: profile the raw layers (size, shape type, columns, CRS)."""
import pandas as pd

from config import RAW, SHAPEFILES, TABLES, ensure_dirs, load_raw

ZIPS = {"ZCTA": "tl_2024_us_zcta520.zip", "Roads": "tl_2024_us_primaryroads.zip",
        "Counties": "tl_2024_us_county.zip"}


def mb(path):
    return round(path.stat().st_size / 1e6, 1)


def main():
    ensure_dirs()
    rows = {}
    for name, shp in SHAPEFILES.items():
        gdf = load_raw(name)
        rows[name] = {
            "Rows": len(gdf),
            "Shape type": ", ".join(sorted(gdf.geom_type.unique())),
            "Attribute columns": len(gdf.columns) - 1,
            "Column names": ", ".join(c for c in gdf.columns if c != "geometry"),
            "CRS": f"{gdf.crs.name} (EPSG:{gdf.crs.to_epsg()})",
            "Units": gdf.crs.axis_info[0].unit_name,
            "Zip (MB)": mb(RAW / ZIPS[name]),
            ".shp (MB)": mb(shp),
            ".dbf (MB)": mb(shp.with_suffix(".dbf")),
        }
    profile = pd.DataFrame(rows)
    profile.to_csv(TABLES / "profile.csv")
    print(profile.to_string())


if __name__ == "__main__":
    main()
