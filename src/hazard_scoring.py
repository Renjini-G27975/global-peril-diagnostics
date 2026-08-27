FEATURE_WEIGHTS = {
    "Burn_Probability": 0.45,
    "Fire_History": 0.20,
    "Slope_Score": 0.15,
    "Fuel_Load": 0.10,
    "Response_Risk_Score": 0.10,
}

def assign_risk_band(score):
    if score <= 25: return "Low"
    if score <= 50: return "Medium"
    if score <= 75: return "High"
    return "Critical"

def calculate_hazard_score(asset_record):
    response_risk = 100 - float(asset_record["Response_Score"])
    features = {
        "Burn_Probability": float(asset_record["Burn_Probability"]),
        "Fire_History": float(asset_record["Fire_History"]),
        "Slope_Score": float(asset_record["Slope_Score"]),
        "Fuel_Load": float(asset_record["Fuel_Load"]),
        "Response_Risk_Score": response_risk,
    }
    contributions = {k: round(v * FEATURE_WEIGHTS[k], 2) for k, v in features.items()}
    score = round(sum(contributions.values()), 2)
    top = sorted(contributions, key=contributions.get, reverse=True)[:3]
    return {"hazard_score": score, "top_drivers": top, "weighted_contributions": contributions}
