from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    procurement_request_id = Column(Integer, ForeignKey("procurement_requests.id"), nullable=True)
    evaluated_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    price_score = Column(Float, default=0)       # 1-10
    quality_score = Column(Float, default=0)      # 1-10
    delivery_score = Column(Float, default=0)     # 1-10
    reliability_score = Column(Float, default=0)  # 1-10
    experience_score = Column(Float, default=0)   # 1-10
    compliance_score = Column(Float, default=0)   # 1-10
    sustainability_score = Column(Float, default=0)  # 1-10

    overall_score = Column(Float, default=0)
    ahp_score = Column(Float, default=0)
    topsis_score = Column(Float, default=0)
    rank = Column(Integer, nullable=True)
    risk_level = Column(String, default="medium")
    recommendation = Column(Text)
    explanation = Column(Text)  # explainable AI output

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    supplier = relationship("Supplier", back_populates="evaluations")
    procurement_request = relationship("ProcurementRequest", back_populates="evaluations")


class EvaluationCriteria(Base):
    __tablename__ = "evaluation_criteria"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(Text)
    weight = Column(Float, default=1.0)
    is_benefit = Column(Integer, default=1)  # 1 = higher is better, 0 = lower is better
    created_at = Column(DateTime(timezone=True), server_default=func.now())
