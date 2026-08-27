from pathlib import Path
import pandas as pd
from src.hazard_scoring import calculate_hazard_score
from src.vulnerability_scoring import calculate_vulnerability_score
from src.risk_scoring import calculate_overall_risk

BASE_DIR = Path(__file__).resolve().parent.parent
ASSET_FILE = BASE_DIR / "data" / "Wildfire_POC_100_Assets.csv"
HAZARD_FILE = BASE_DIR / "data" / "Wildfire_Hazard_Features_100_Assets.csv"

def load_and_merge_data():
    assets, hazards = pd.read_csv(ASSET_FILE), pd.read_csv(HAZARD_FILE)
    assets.columns, hazards.columns = assets.columns.str.strip(), hazards.columns.str.strip()
    for frame in (assets, hazards):
        if "Asset_ID" not in frame.columns: raise ValueError("Asset_ID is required in both input files.")
        frame["Asset_ID"] = frame["Asset_ID"].astype(str).str.strip().str.upper()
        if frame["Asset_ID"].duplicated().any(): raise ValueError("Duplicate Asset_ID values found.")
    merged = assets.merge(hazards, on="Asset_ID", how="inner", validate="one_to_one")
    if merged.empty: raise ValueError("No matching Asset_ID values found.")
    return merged

MASTER_DATA = load_and_merge_data()

def get_clients():
    return sorted(MASTER_DATA["Client"].dropna().unique().tolist())

def get_assets_by_client(client_name):
    rows = MASTER_DATA[MASTER_DATA["Client"].astype(str).str.lower() == client_name.strip().lower()]
    cols = ["Asset_ID","Client","Latitude","Longitude","TIV_USD_Million","Business_Criticality"]
    return rows[cols].to_dict(orient="records")

def score_asset(asset_id, peril="wildfire"):
    if peril.lower() != "wildfire": raise ValueError(f"{peril.title()} scoring is not available in this demo.")
    row = MASTER_DATA[MASTER_DATA["Asset_ID"] == asset_id.strip().upper()]
    if row.empty: raise ValueError(f"Asset {asset_id.strip().upper()} was not found.")
    a = row.iloc[0].to_dict()
    hazard = calculate_hazard_score(a)
    vulnerability = calculate_vulnerability_score(a)
    overall = calculate_overall_risk(hazard["hazard_score"], vulnerability["vulnerability_score"], a["Business_Criticality"])
    return {
        "asset_id": a["Asset_ID"], "client": a["Client"], "peril": "Wildfire",
        "latitude": a["Latitude"], "longitude": a["Longitude"], "tiv_usd_million": a["TIV_USD_Million"],
        "business_criticality": a["Business_Criticality"], "occupancy": a["Occupancy"],
        "construction_type": a["Construction_Type"], "year_built": int(a["Year_Built"]),
        "hazard_features": {"burn_probability": a["Burn_Probability"], "fire_history": a["Fire_History"],
            "slope_score": a["Slope_Score"], "fuel_load": a["Fuel_Load"], "response_score": a["Response_Score"]},
        **hazard, **vulnerability, **overall,
    }

def get_top_risk_assets(client_name, peril="wildfire", limit=3):
    assets = get_assets_by_client(client_name)
    scored = [score_asset(a["Asset_ID"], peril) for a in assets]
    scored.sort(key=lambda x: (x["overall_risk_score"], x["hazard_score"]), reverse=True)
    return [{"rank": i+1, "asset_id": r["asset_id"], "business_criticality": r["business_criticality"],
             "hazard_score": r["hazard_score"], "vulnerability_score": r["vulnerability_score"],
             "overall_risk_score": r["overall_risk_score"], "risk_band": r["risk_band"]}
            for i, r in enumerate(scored[:limit])]
