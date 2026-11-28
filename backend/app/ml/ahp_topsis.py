import numpy as np
from typing import Dict, List, Tuple

DEFAULT_WEIGHTS = {
    "price": 0.20,
    "quality": 0.20,
    "delivery": 0.15,
    "reliability": 0.15,
    "experience": 0.10,
    "compliance": 0.10,
    "sustainability": 0.10,
}

CRITERIA_BENEFIT = {
    "price": False,
    "quality": True,
    "delivery": True,
    "reliability": True,
    "experience": True,
    "compliance": True,
    "sustainability": True,
}


def calculate_ahp_scores(
    scores_matrix: np.ndarray,
    weights: Dict[str, float] | None = None,
) -> np.ndarray:
    """Analytic Hierarchy Process scoring.

    scores_matrix: (n_suppliers, n_criteria) with values 1-10
    weights: dict mapping criteria name to weight (must sum to ~1)
    Returns: array of weighted scores per supplier.
    """
    w = weights or DEFAULT_WEIGHTS
    weight_array = np.array([w[k] for k in sorted(w.keys())])
    weight_array = weight_array / weight_array.sum()

    sorted_keys = sorted(w.keys())
    col_order = ["compliance", "delivery", "experience", "price", "quality", "reliability", "sustainability"]

    normalized = scores_matrix / scores_matrix.max(axis=0, keepdims=True).clip(min=1e-9)

    for i, key in enumerate(col_order):
        if not CRITERIA_BENEFIT.get(key, True):
            normalized[:, i] = 1 - normalized[:, i] + 0.1

    ahp_scores = normalized @ weight_array
    return ahp_scores


def calculate_topsis_scores(
    scores_matrix: np.ndarray,
    weights: Dict[str, float] | None = None,
) -> np.ndarray:
    """TOPSIS (Technique for Order of Preference by Similarity to Ideal Solution).

    Returns: closeness coefficient per supplier (0-1, higher is better).
    """
    w = weights or DEFAULT_WEIGHTS
    weight_array = np.array([w[k] for k in sorted(w.keys())])
    weight_array = weight_array / weight_array.sum()

    col_order = sorted(w.keys())

    norm_denom = np.sqrt((scores_matrix ** 2).sum(axis=0)).clip(min=1e-9)
    normalized = scores_matrix / norm_denom

    weighted = normalized * weight_array

    benefit_mask = np.array([CRITERIA_BENEFIT.get(k, True) for k in col_order])
    cost_mask = ~benefit_mask

    ideal_best = np.where(benefit_mask, weighted.max(axis=0), weighted.min(axis=0))
    ideal_worst = np.where(benefit_mask, weighted.min(axis=0), weighted.max(axis=0))

    dist_best = np.sqrt(((weighted - ideal_best) ** 2).sum(axis=1))
    dist_worst = np.sqrt(((weighted - ideal_worst) ** 2).sum(axis=1))

    closeness = dist_worst / (dist_best + dist_worst + 1e-9)
    return closeness


def rank_suppliers(
    supplier_scores: List[Dict],
    weights: Dict[str, float] | None = None,
) -> List[Dict]:
    """Given a list of supplier score dicts, compute AHP + TOPSIS rankings.

    Each dict: {supplier_id, supplier_name, price, quality, delivery, reliability,
                experience, compliance, sustainability}
    """
    if not supplier_scores:
        return []

    criteria = sorted(DEFAULT_WEIGHTS.keys())
    matrix = np.array([[s[c] for c in criteria] for s in supplier_scores], dtype=float)

    ahp = calculate_ahp_scores(matrix, weights)
    topsis = calculate_topsis_scores(matrix, weights)

    combined = 0.5 * ahp / (ahp.max() + 1e-9) + 0.5 * topsis / (topsis.max() + 1e-9)

    ranked_indices = np.argsort(-combined)

    results = []
    for rank, idx in enumerate(ranked_indices, 1):
        s = supplier_scores[idx]
        score = combined[idx]

        if score >= 0.7:
            risk = "low"
            rec = "Highly recommended"
        elif score >= 0.4:
            risk = "medium"
            rec = "Recommended with conditions"
        else:
            risk = "high"
            rec = "Not recommended"

        top_criteria = sorted(criteria, key=lambda c: s[c], reverse=True)[:3]
        explanation = (
            f"Ranked #{rank} with combined score {score:.3f}. "
            f"Strongest areas: {', '.join(top_criteria)}. "
            f"AHP score: {ahp[idx]:.3f}, TOPSIS closeness: {topsis[idx]:.3f}."
        )

        results.append({
            "supplier_id": s["supplier_id"],
            "supplier_name": s["supplier_name"],
            "ahp_score": round(float(ahp[idx]), 4),
            "topsis_score": round(float(topsis[idx]), 4),
            "combined_score": round(float(score), 4),
            "rank": rank,
            "risk_level": risk,
            "recommendation": rec,
            "explanation": explanation,
        })

    return results
