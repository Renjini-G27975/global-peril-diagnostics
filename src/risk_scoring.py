from src.hazard_scoring import assign_risk_band

RISK_WEIGHTS = {"Hazard_Score": 0.65, "Vulnerability_Score": 0.35}
# Business criticality modifies business-prioritized risk after hazard + vulnerability.
CRITICALITY_MULTIPLIERS = {"Low": 0.90, "Medium": 1.00, "High": 1.10}

def calculate_overall_risk(hazard_score, vulnerability_score, business_criticality):
    base = round(hazard_score * RISK_WEIGHTS["Hazard_Score"] + vulnerability_score * RISK_WEIGHTS["Vulnerability_Score"], 2)
    multiplier = CRITICALITY_MULTIPLIERS.get(str(business_criticality), 1.0)
    overall = round(min(100, base * multiplier), 2)
    return {"base_risk_score": base, "business_criticality_multiplier": multiplier,
            "overall_risk_score": overall, "risk_band": assign_risk_band(overall),
            "overall_formula": "(0.65 x Hazard Score + 0.35 x Vulnerability Score) x Business Criticality Multiplier"}
