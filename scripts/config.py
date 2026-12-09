"""Shared paths, parameters and lookup tables used by every workflow step."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"

SHAPEFILES = {
    "ZCTA": RAW / "zcta" / "tl_2024_us_zcta520.shp",
    "Roads": RAW / "roads" / "tl_2024_us_primaryroads.shp",
    "Counties": RAW / "county" / "tl_2024_us_county.shp",
}

SCOPE = "50_states_dc"
MIN_SHARE = 0.01
MIN_ROAD_KM = 0.5
MIN_KM2 = 1
EQUAL_AREA = 5070

TERRITORIES = ["60", "66", "69", "72", "78"]
AK_HI = ["02", "15"]
STATES = {
    "01": "AL", "02": "AK", "04": "AZ", "05": "AR", "06": "CA", "08": "CO", "09": "CT", "10": "DE",
    "11": "DC", "12": "FL", "13": "GA", "15": "HI", "16": "ID", "17": "IL", "18": "IN", "19": "IA",
    "20": "KS", "21": "KY", "22": "LA", "23": "ME", "24": "MD", "25": "MA", "26": "MI", "27": "MN",
    "28": "MS", "29": "MO", "30": "MT", "31": "NE", "32": "NV", "33": "NH", "34": "NJ", "35": "NM",
    "36": "NY", "37": "NC", "38": "ND", "39": "OH", "40": "OK", "41": "OR", "42": "PA", "44": "RI",
    "45": "SC", "46": "SD", "47": "TN", "48": "TX", "49": "UT", "50": "VT", "51": "VA", "53": "WA",
    "54": "WV", "55": "WI", "56": "WY",
}
REGIONS = {
    "Northeast": ["CT", "ME", "MA", "NH", "RI", "VT", "NJ", "NY", "PA"],
    "Midwest": ["IL", "IN", "MI", "OH", "WI", "IA", "KS", "MN", "MO", "NE", "ND", "SD"],
    "South": ["DE", "DC", "FL", "GA", "MD", "NC", "SC", "VA", "WV", "AL", "KY", "MS", "TN", "AR",
              "LA", "OK", "TX"],
    "West": ["AZ", "CO", "ID", "MT", "NV", "NM", "UT", "WY", "AK", "CA", "HI", "OR", "WA"],
}
STATE_TO_REGION = {s: r for r, states in REGIONS.items() for s in states}

CODE_DTYPES = {col: str for col in [
    "ZCTA5CE20", "GEOID20", "GEOIDFQ20", "CLASSFP20", "MTFCC20", "FUNCSTAT20",
    "GEOID", "GEOIDFQ", "STATEFP", "COUNTYFP", "COUNTYNS", "LSAD", "CLASSFP", "MTFCC", "FUNCSTAT",
    "county_statefp", "LINEARID",
]}


def ensure_dirs():
    for folder in (RAW, PROCESSED, TABLES, FIGURES):
        folder.mkdir(parents=True, exist_ok=True)


def load_raw(name):
    import geopandas as gpd
    return gpd.read_file(SHAPEFILES[name])


def read_table(path):
    import pandas as pd
    return pd.read_csv(path, dtype=CODE_DTYPES)


def analysis_sample(zt):
    keep = zt["county_type"].ne("unassigned") & zt["region"].notna() & (zt["land_km2"] >= MIN_KM2)
    return zt[keep].copy()
