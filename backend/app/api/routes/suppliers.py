from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.supplier import Supplier, PerformanceRecord
from app.schemas.supplier import SupplierCreate, SupplierUpdate, SupplierOut, PerformanceRecordOut

router = APIRouter(prefix="/api/suppliers", tags=["suppliers"])


@router.get("/", response_model=List[SupplierOut])
def list_suppliers(
    category: Optional[str] = None,
    country: Optional[str] = None,
    risk_level: Optional[str] = None,
    is_active: Optional[bool] = True,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = db.query(Supplier)
    if category:
        q = q.filter(Supplier.category == category)
    if country:
        q = q.filter(Supplier.country == country)
    if risk_level:
        q = q.filter(Supplier.risk_level == risk_level)
    if is_active is not None:
        q = q.filter(Supplier.is_active == is_active)
    return q.offset(skip).limit(limit).all()


@router.get("/{supplier_id}", response_model=SupplierOut)
def get_supplier(supplier_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return supplier


@router.post("/", response_model=SupplierOut)
def create_supplier(data: SupplierCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    supplier = Supplier(**data.model_dump(), user_id=user.id)
    db.add(supplier)
    db.commit()
    db.refresh(supplier)
    return supplier


@router.put("/{supplier_id}", response_model=SupplierOut)
def update_supplier(supplier_id: int, data: SupplierUpdate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    for key, val in data.model_dump(exclude_unset=True).items():
        setattr(supplier, key, val)
    db.commit()
    db.refresh(supplier)
    return supplier


@router.delete("/{supplier_id}")
def delete_supplier(supplier_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    supplier.is_active = False
    db.commit()
    return {"detail": "Supplier deactivated"}


@router.get("/{supplier_id}/performance", response_model=List[PerformanceRecordOut])
def get_performance(supplier_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(PerformanceRecord).filter(PerformanceRecord.supplier_id == supplier_id).order_by(PerformanceRecord.period).all()
