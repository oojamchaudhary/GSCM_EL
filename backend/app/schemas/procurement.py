from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ProcurementCreate(BaseModel):
    title: str
    description: Optional[str] = None
    product_category: str
    quantity: int
    budget: float
    currency: str = "USD"
    delivery_deadline: Optional[datetime] = None
    quality_requirements: Optional[str] = None


class ProcurementOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    product_category: str
    quantity: int
    budget: float
    currency: str
    delivery_deadline: Optional[datetime]
    quality_requirements: Optional[str]
    status: str
    created_by: int
    awarded_supplier_id: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


class QuotationCreate(BaseModel):
    procurement_request_id: int
    supplier_id: int
    unit_price: float
    total_price: float
    delivery_days: int
    warranty_months: int = 0
    notes: Optional[str] = None


class QuotationOut(BaseModel):
    id: int
    procurement_request_id: int
    supplier_id: int
    unit_price: float
    total_price: float
    delivery_days: int
    warranty_months: int
    notes: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
