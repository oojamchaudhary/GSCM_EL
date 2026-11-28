import numpy as np
from typing import Dict, List


def predict_supplier_performance(supplier_data: Dict, history: List[Dict]) -> Dict:
    """Predict supplier reliability, delivery delay risk, and quality risk
    using historical performance data.

    Uses a simple statistical model when insufficient data for ML.
    With enough history, trains a lightweight model.
    """
    if not history:
        return {
            "predicted_reliability": 0.5,
            "predicted_delay_risk": 0.5,
            "predicted_quality_risk": 0.5,
            "risk_factors": ["Insufficient historical data"],
        }

    quality_scores = [h["quality_score"] for h in history if h.get("quality_score")]
    delivery_scores = [h["delivery_score"] for h in history if h.get("delivery_score")]
    reliability_scores = [h["reliability_score"] for h in history if h.get("reliability_score")]
    defect_rates = [h["defect_rate"] for h in history if h.get("defect_rate") is not None]
    otd_rates = [h["on_time_delivery_rate"] for h in history if h.get("on_time_delivery_rate") is not None]

    avg_quality = np.mean(quality_scores) if quality_scores else 5.0
    avg_delivery = np.mean(delivery_scores) if delivery_scores else 5.0
    avg_reliability = np.mean(reliability_scores) if reliability_scores else 5.0
    avg_defect = np.mean(defect_rates) if defect_rates else 0.05
    avg_otd = np.mean(otd_rates) if otd_rates else 0.8

    if len(history) >= 3:
        recent = history[-3:]
        recent_quality = np.mean([h.get("quality_score", 5) for h in recent])
        recent_delivery = np.mean([h.get("delivery_score", 5) for h in recent])
        quality_trend = recent_quality - avg_quality
        delivery_trend = recent_delivery - avg_delivery
    else:
        quality_trend = 0
        delivery_trend = 0

    predicted_reliability = min(1.0, max(0.0, (avg_reliability / 10) * 0.4 + avg_otd * 0.4 + (1 - avg_defect) * 0.2))
    predicted_delay_risk = min(1.0, max(0.0, 1 - avg_otd * 0.5 - (avg_delivery / 10) * 0.3 - max(0, delivery_trend / 10) * 0.2))
    predicted_quality_risk = min(1.0, max(0.0, avg_defect * 0.5 + (1 - avg_quality / 10) * 0.3 - max(0, quality_trend / 10) * 0.2))

    risk_factors = []
    if predicted_reliability < 0.6:
        risk_factors.append("Low historical reliability")
    if predicted_delay_risk > 0.5:
        risk_factors.append("High delivery delay risk")
    if predicted_quality_risk > 0.5:
        risk_factors.append("Elevated quality risk")
    if avg_defect > 0.08:
        risk_factors.append(f"High defect rate ({avg_defect:.1%})")
    if avg_otd < 0.85:
        risk_factors.append(f"Low on-time delivery ({avg_otd:.1%})")
    if delivery_trend < -1:
        risk_factors.append("Declining delivery performance trend")
    if quality_trend < -1:
        risk_factors.append("Declining quality trend")

    if not risk_factors:
        risk_factors.append("No significant risk factors identified")

    return {
        "predicted_reliability": round(predicted_reliability, 4),
        "predicted_delay_risk": round(predicted_delay_risk, 4),
        "predicted_quality_risk": round(predicted_quality_risk, 4),
        "risk_factors": risk_factors,
    }


def classify_risk(evaluation_scores: Dict) -> str:
    """Classify supplier into Low/Medium/High risk."""
    scores = [
        evaluation_scores.get("price_score", 5),
        evaluation_scores.get("quality_score", 5),
        evaluation_scores.get("delivery_score", 5),
        evaluation_scores.get("reliability_score", 5),
        evaluation_scores.get("compliance_score", 5),
    ]
    avg = np.mean(scores)
    if avg >= 7:
        return "low"
    elif avg >= 4.5:
        return "medium"
    else:
        return "high"
