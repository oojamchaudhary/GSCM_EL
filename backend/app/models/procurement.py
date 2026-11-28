from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, func
from sqlalchemy.orm import relationship

from app.core.database import Base


class ProcurementRequest(Base):
    __tablename__ = "procurement_requests"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    product_category = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    budget = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    delivery_deadline = Column(DateTime(timezone=True))
    quality_requirements = Column(Text)
    status = Column(String, default="open")  # open, evaluating, awarded, closed
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    awarded_supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    quotations = relationship("Quotation", back_populates="procurement_request")
    evaluations = relationship("Evaluation", back_populates="procurement_request")


class Quotation(Base):
    __tablename__ = "quotations"

    id = Column(Integer, primary_key=True, index=True)
    procurement_request_id = Column(Integer, ForeignKey("procurement_requests.id"), nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    delivery_days = Column(Integer, nullable=False)
    warranty_months = Column(Integer, default=0)
    notes = Column(Text)
    status = Column(String, default="submitted")  # submitted, under_review, accepted, rejected
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    procurement_request = relationship("ProcurementRequest", back_populates="quotations")
    supplier = relationship("Supplier", back_populates="quotations")
