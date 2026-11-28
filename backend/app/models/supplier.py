from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    contact_person = Column(String)
    email = Column(String)
    phone = Column(String)
    address = Column(Text)
    city = Column(String)
    country = Column(String)
    category = Column(String)  # raw_materials, electronics, services, logistics, etc.
    description = Column(Text)
    website = Column(String)
    registration_number = Column(String)
    is_active = Column(Boolean, default=True)
    is_certified = Column(Boolean, default=False)
    certifications = Column(Text)  # JSON string of certifications
    year_established = Column(Integer)
    employee_count = Column(Integer)
    annual_revenue = Column(Float)
    risk_level = Column(String, default="medium")  # low, medium, high
    overall_score = Column(Float, default=0.0)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    evaluations = relationship("Evaluation", back_populates="supplier")
    quotations = relationship("Quotation", back_populates="supplier")
    performance_records = relationship("PerformanceRecord", back_populates="supplier")


class PerformanceRecord(Base):
    __tablename__ = "performance_records"

    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    period = Column(String, nullable=False)  # e.g. "2024-Q1"
    quality_score = Column(Float, default=0)
    delivery_score = Column(Float, default=0)
    price_score = Column(Float, default=0)
    reliability_score = Column(Float, default=0)
    overall_score = Column(Float, default=0)
    orders_completed = Column(Integer, default=0)
    defect_rate = Column(Float, default=0)
    on_time_delivery_rate = Column(Float, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    supplier = relationship("Supplier", back_populates="performance_records")
