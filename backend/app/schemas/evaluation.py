from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict


class EvaluationCreate(BaseModel):
    supplier_id: int
    procurement_request_id: Optional[int] = None
    price_score: float
    quality_score: float
    delivery_score: float
    reliability_score: float
    experience_score: float
    compliance_score: float
    sustainability_score: float


class EvaluationOut(BaseModel):
    id: int
    supplier_id: int
    procurement_request_id: Optional[int]
    evaluated_by: int
    price_score: float
    quality_score: float
    delivery_score: float
    reliability_score: float
    experience_score: float
    compliance_score: float
    sustainability_score: float
    overall_score: float
    ahp_score: float
    topsis_score: float
    rank: Optional[int]
    risk_level: str
    recommendation: Optional[str]
    explanation: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class RankingRequest(BaseModel):
    supplier_ids: List[int]
    procurement_request_id: Optional[int] = None
    weights: Optional[Dict[str, float]] = None


class RankingResult(BaseModel):
    supplier_id: int
    supplier_name: str
    ahp_score: float
    topsis_score: float
    combined_score: float
    rank: int
    risk_level: str
    recommendation: str
    explanation: str


class WhatIfRequest(BaseModel):
    supplier_ids: List[int]
    weights: Dict[str, float]


class PredictionResult(BaseModel):
    supplier_id: int
    supplier_name: str
    predicted_reliability: float
    predicted_delay_risk: float
    predicted_quality_risk: float
    risk_factors: List[str]
