from core.models import Analysis

def finalize_analysis(llm_json):
    score = int(llm_json.get("risk_score", 30))
    summary = llm_json.get("summary","")
    level = llm_json.get("risk_level","LOW")
    reasons = llm_json.get("reasons", [])
    if score < 40:
        level = "LOW"
    elif score < 70:
        level = "MEDIUM"
    else:
        level = "HIGH"
    return Analysis(summary=summary, risk_score=score, risk_level=level, top_reasons=reasons)
