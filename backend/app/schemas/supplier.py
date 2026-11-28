from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class SupplierCreate(BaseModel):
    name: str
    contact_person: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    registration_number: Optional[str] = None
    is_certified: bool = False
    certifications: Optional[str] = None
    year_established: Optional[int] = None
    employee_count: Optional[int] = None
    annual_revenue: Optional[float] = None


class SupplierUpdate(SupplierCreate):
    name: Optional[str] = None


class SupplierOut(BaseModel):
    id: int
    name: str
    contact_person: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    address: Optional[str]
    city: Optional[str]
    country: Optional[str]
    category: Optional[str]
    description: Optional[str]
    website: Optional[str]
    registration_number: Optional[str]
    is_active: bool
    is_certified: bool
    certifications: Optional[str]
    year_established: Optional[int]
    employee_count: Optional[int]
    annual_revenue: Optional[float]
    risk_level: Optional[str]
    overall_score: Optional[float]
    created_at: datetime

    class Config:
        from_attributes = True


class PerformanceRecordOut(BaseModel):
    id: int
    supplier_id: int
    period: str
    quality_score: float
    delivery_score: float
    price_score: float
    reliability_score: float
    overall_score: float
    orders_completed: int
    defect_rate: float
    on_time_delivery_rate: float
    created_at: datetime

    class Config:
        from_attributes = True
