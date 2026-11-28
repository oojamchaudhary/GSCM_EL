from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.supplier import Supplier, PerformanceRecord
from app.models.evaluation import Evaluation
from app.schemas.evaluation import (
    EvaluationCreate, EvaluationOut, RankingRequest, RankingResult,
    WhatIfRequest, PredictionResult,
)
from app.ml.ahp_topsis import rank_suppliers
from app.ml.predictor import predict_supplier_performance, classify_risk

router = APIRouter(prefix="/api/evaluation", tags=["evaluation"])


@router.get("/", response_model=List[EvaluationOut])
def list_evaluations(
    supplier_id: int | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = db.query(Evaluation)
    if supplier_id:
        q = q.filter(Evaluation.supplier_id == supplier_id)
    return q.order_by(Evaluation.created_at.desc()).all()


@router.post("/", response_model=EvaluationOut)
def create_evaluation(data: EvaluationCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    risk = classify_risk(data.model_dump())
    scores = data.model_dump()
    criteria_scores = [scores[k] for k in ["price_score", "quality_score", "delivery_score",
                                             "reliability_score", "experience_score",
                                             "compliance_score", "sustainability_score"]]
    overall = sum(criteria_scores) / len(criteria_scores)

    evaluation = Evaluation(
        **data.model_dump(),
        evaluated_by=user.id,
        overall_score=round(overall, 2),
        risk_level=risk,
    )
    db.add(evaluation)
    db.commit()
    db.refresh(evaluation)

    supplier = db.query(Supplier).filter(Supplier.id == data.supplier_id).first()
    if supplier:
        supplier.overall_score = round(overall, 2)
        supplier.risk_level = risk
        db.commit()

    return evaluation


@router.post("/rank", response_model=List[RankingResult])
def rank(data: RankingRequest, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    supplier_scores = []
    for sid in data.supplier_ids:
        evals = db.query(Evaluation).filter(Evaluation.supplier_id == sid).all()
        if not evals:
            supplier = db.query(Supplier).filter(Supplier.id == sid).first()
            if not supplier:
                continue
            supplier_scores.append({
                "supplier_id": sid,
                "supplier_name": supplier.name,
                "compliance": 5.0, "delivery": 5.0, "experience": 5.0,
                "price": 5.0, "quality": 5.0, "reliability": 5.0, "sustainability": 5.0,
            })
            continue

        supplier = db.query(Supplier).filter(Supplier.id == sid).first()
        avg = lambda attr: sum(getattr(e, attr) for e in evals) / len(evals)
        supplier_scores.append({
            "supplier_id": sid,
            "supplier_name": supplier.name if supplier else f"Supplier {sid}",
            "compliance": avg("compliance_score"),
            "delivery": avg("delivery_score"),
            "experience": avg("experience_score"),
            "price": avg("price_score"),
            "quality": avg("quality_score"),
            "reliability": avg("reliability_score"),
            "sustainability": avg("sustainability_score"),
        })

    results = rank_suppliers(supplier_scores, data.weights)

    for r in results:
        evals = db.query(Evaluation).filter(Evaluation.supplier_id == r["supplier_id"]).all()
        for e in evals:
            e.ahp_score = r["ahp_score"]
            e.topsis_score = r["topsis_score"]
            e.rank = r["rank"]
            e.risk_level = r["risk_level"]
            e.recommendation = r["recommendation"]
            e.explanation = r["explanation"]
        supplier = db.query(Supplier).filter(Supplier.id == r["supplier_id"]).first()
        if supplier:
            supplier.overall_score = r["combined_score"]
            supplier.risk_level = r["risk_level"]
    db.commit()

    return [RankingResult(**r) for r in results]


@router.post("/what-if", response_model=List[RankingResult])
def what_if(data: WhatIfRequest, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    supplier_scores = []
    for sid in data.supplier_ids:
        evals = db.query(Evaluation).filter(Evaluation.supplier_id == sid).all()
        supplier = db.query(Supplier).filter(Supplier.id == sid).first()
        if not supplier:
            continue
        if not evals:
            supplier_scores.append({
                "supplier_id": sid,
                "supplier_name": supplier.name,
                "compliance": 5.0, "delivery": 5.0, "experience": 5.0,
                "price": 5.0, "quality": 5.0, "reliability": 5.0, "sustainability": 5.0,
            })
        else:
            avg = lambda attr: sum(getattr(e, attr) for e in evals) / len(evals)
            supplier_scores.append({
                "supplier_id": sid,
                "supplier_name": supplier.name,
                "compliance": avg("compliance_score"),
                "delivery": avg("delivery_score"),
                "experience": avg("experience_score"),
                "price": avg("price_score"),
                "quality": avg("quality_score"),
                "reliability": avg("reliability_score"),
                "sustainability": avg("sustainability_score"),
            })

    results = rank_suppliers(supplier_scores, data.weights)
    return [RankingResult(**r) for r in results]


@router.get("/predict/{supplier_id}", response_model=PredictionResult)
def predict(supplier_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    history = db.query(PerformanceRecord).filter(
        PerformanceRecord.supplier_id == supplier_id
    ).order_by(PerformanceRecord.period).all()

    history_dicts = [
        {
            "quality_score": h.quality_score,
            "delivery_score": h.delivery_score,
            "reliability_score": h.reliability_score,
            "defect_rate": h.defect_rate,
            "on_time_delivery_rate": h.on_time_delivery_rate,
        }
        for h in history
    ]

    prediction = predict_supplier_performance({}, history_dicts)

    return PredictionResult(
        supplier_id=supplier_id,
        supplier_name=supplier.name,
        **prediction,
    )
