from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.supplier import Supplier, PerformanceRecord
from app.models.procurement import ProcurementRequest, Quotation
from app.models.evaluation import Evaluation

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
def get_stats(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    total_suppliers = db.query(Supplier).count()
    active_suppliers = db.query(Supplier).filter(Supplier.is_active == True).count()
    avg_score = db.query(func.avg(Supplier.overall_score)).filter(Supplier.overall_score > 0).scalar() or 0
    total_procurement = db.query(ProcurementRequest).count()
    open_procurement = db.query(ProcurementRequest).filter(ProcurementRequest.status == "open").count()
    total_quotations = db.query(Quotation).count()
    total_evaluations = db.query(Evaluation).count()

    return {
        "total_suppliers": total_suppliers,
        "active_suppliers": active_suppliers,
        "average_score": round(float(avg_score), 2),
        "total_procurement_requests": total_procurement,
        "open_procurement_requests": open_procurement,
        "total_quotations": total_quotations,
        "total_evaluations": total_evaluations,
    }


@router.get("/supplier-rankings")
def get_supplier_rankings(limit: int = 10, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    suppliers = (
        db.query(Supplier)
        .filter(Supplier.is_active == True, Supplier.overall_score > 0)
        .order_by(Supplier.overall_score.desc())
        .limit(limit)
        .all()
    )
    return [
        {"id": s.id, "name": s.name, "score": s.overall_score, "risk_level": s.risk_level, "category": s.category}
        for s in suppliers
    ]


@router.get("/risk-distribution")
def get_risk_distribution(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    results = (
        db.query(Supplier.risk_level, func.count(Supplier.id))
        .filter(Supplier.is_active == True)
        .group_by(Supplier.risk_level)
        .all()
    )
    return [{"risk_level": r[0] or "unrated", "count": r[1]} for r in results]


@router.get("/category-distribution")
def get_category_distribution(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    results = (
        db.query(Supplier.category, func.count(Supplier.id))
        .filter(Supplier.is_active == True)
        .group_by(Supplier.category)
        .all()
    )
    return [{"category": r[0] or "uncategorized", "count": r[1]} for r in results]


@router.get("/performance-trends")
def get_performance_trends(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    records = (
        db.query(PerformanceRecord)
        .order_by(PerformanceRecord.period)
        .all()
    )
    periods = {}
    for r in records:
        if r.period not in periods:
            periods[r.period] = {"period": r.period, "avg_quality": [], "avg_delivery": [], "avg_overall": []}
        periods[r.period]["avg_quality"].append(r.quality_score)
        periods[r.period]["avg_delivery"].append(r.delivery_score)
        periods[r.period]["avg_overall"].append(r.overall_score)

    return [
        {
            "period": p["period"],
            "avg_quality": round(sum(p["avg_quality"]) / len(p["avg_quality"]), 2),
            "avg_delivery": round(sum(p["avg_delivery"]) / len(p["avg_delivery"]), 2),
            "avg_overall": round(sum(p["avg_overall"]) / len(p["avg_overall"]), 2),
        }
        for p in periods.values()
    ]


@router.get("/price-vs-quality")
def get_price_vs_quality(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    evals = db.query(Evaluation).all()
    seen = {}
    for e in evals:
        if e.supplier_id not in seen:
            from app.models.supplier import Supplier as S
            supplier = db.query(S).filter(S.id == e.supplier_id).first()
            seen[e.supplier_id] = {
                "supplier_id": e.supplier_id,
                "supplier_name": supplier.name if supplier else f"Supplier {e.supplier_id}",
                "price_scores": [],
                "quality_scores": [],
            }
        seen[e.supplier_id]["price_scores"].append(e.price_score)
        seen[e.supplier_id]["quality_scores"].append(e.quality_score)

    return [
        {
            "supplier_id": v["supplier_id"],
            "supplier_name": v["supplier_name"],
            "avg_price_score": round(sum(v["price_scores"]) / len(v["price_scores"]), 2),
            "avg_quality_score": round(sum(v["quality_scores"]) / len(v["quality_scores"]), 2),
        }
        for v in seen.values()
    ]
