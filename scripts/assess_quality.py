"""Step 3: pre-integration quality assessment (accuracy, completeness, timeliness, consistency)."""
import pandas as pd

from config import TABLES, ensure_dirs, load_raw

EXPECTED_ROWS = {"ZCTA": 33791, "Counties": 3235}
VINTAGE = {
    "ZCTA": "2020 Census boundaries (2024 release)",
    "Roads": "2024 release",
    "Counties": "Boundaries as of Jan 1, 2024 (2024 release)",
}
ID_COLUMN = {"ZCTA": "ZCTA5CE20", "Roads": "LINEARID", "Counties": "GEOID"}
POINT_COLUMNS = {"ZCTA": ["INTPTLAT20", "INTPTLON20"], "Counties": ["INTPTLAT", "INTPTLON"]}
CODE_COLUMN = {"ZCTA": "ZCTA5CE20", "Counties": "GEOID"}


def main():
    ensure_dirs()
    layers = {name: load_raw(name) for name in ("ZCTA", "Roads", "Counties")}
    reference_crs = layers["ZCTA"].crs
    checks = []

    def check(dimension, dataset, test, result, issue):
        checks.append({"Dimension": dimension, "Dataset": dataset, "Check": test,
                       "Result": result, "Issue": "yes" if issue else "no"})

    for name, gdf in layers.items():
        n_invalid = int((~gdf.is_valid).sum())
        n_empty = int((gdf.geometry.is_empty | gdf.geometry.isna()).sum())
        check("Accuracy", name, "Invalid geometries", n_invalid, n_invalid > 0)
        check("Accuracy", name, "Empty geometries", n_empty, n_empty > 0)

        missing = gdf.drop(columns="geometry").isna().sum()
        missing = missing[missing > 0]
        check("Completeness", name, "Columns with missing values",
              ", ".join(f"{col} ({n:,})" for col, n in missing.items()) or "none", len(missing) > 0)
        if name in EXPECTED_ROWS:
            check("Completeness", name, "Rows vs. count in metadata",
                  f"{len(gdf):,} of {EXPECTED_ROWS[name]:,}", len(gdf) != EXPECTED_ROWS[name])

        check("Timeliness", name, "Data vintage", VINTAGE[name], name == "ZCTA")

        check("Consistency", name, "CRS matches other layers", gdf.crs.to_string(), gdf.crs != reference_crs)
        n_dup = int(gdf[ID_COLUMN[name]].duplicated().sum())
        check("Consistency", name, f"Duplicate IDs ({ID_COLUMN[name]})", n_dup, n_dup > 0)

        if name in POINT_COLUMNS:
            as_text = [c for c in POINT_COLUMNS[name] if not pd.api.types.is_numeric_dtype(gdf[c])]
            check("Consistency", name, "Interior-point coordinates stored as text",
                  ", ".join(as_text) or "none", len(as_text) > 0)
        if name in CODE_COLUMN:
            ok = bool(gdf[CODE_COLUMN[name]].str.len().eq(5).all())
            check("Consistency", name, f"{CODE_COLUMN[name]} codes are 5-character text (leading zeros kept)",
                  ok, not ok)

    check("Accuracy", "All", "Boundary precision (per Census metadata)",
          "Coordinates are less precise than their 6 decimals suggest; layers may not align exactly", True)

    quality = pd.DataFrame(checks)
    quality.to_csv(TABLES / "quality_pre_integration.csv", index=False)
    print(quality.to_string(index=False))


if __name__ == "__main__":
    main()
