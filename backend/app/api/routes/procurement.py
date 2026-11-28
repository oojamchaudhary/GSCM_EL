from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.procurement import ProcurementRequest, Quotation
from app.schemas.procurement import ProcurementCreate, ProcurementOut, QuotationCreate, QuotationOut

router = APIRouter(prefix="/api/procurement", tags=["procurement"])


@router.get("/", response_model=List[ProcurementOut])
def list_requests(
    status: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = db.query(ProcurementRequest)
    if status:
        q = q.filter(ProcurementRequest.status == status)
    return q.order_by(ProcurementRequest.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{request_id}", response_model=ProcurementOut)
def get_request(request_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    pr = db.query(ProcurementRequest).filter(ProcurementRequest.id == request_id).first()
    if not pr:
        raise HTTPException(status_code=404, detail="Procurement request not found")
    return pr


@router.post("/", response_model=ProcurementOut)
def create_request(data: ProcurementCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    pr = ProcurementRequest(**data.model_dump(), created_by=user.id)
    db.add(pr)
    db.commit()
    db.refresh(pr)
    return pr


@router.put("/{request_id}/status")
def update_status(request_id: int, status: str, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    pr = db.query(ProcurementRequest).filter(ProcurementRequest.id == request_id).first()
    if not pr:
        raise HTTPException(status_code=404, detail="Procurement request not found")
    pr.status = status
    db.commit()
    return {"detail": "Status updated"}


# --- Quotations ---

@router.get("/{request_id}/quotations", response_model=List[QuotationOut])
def list_quotations(request_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Quotation).filter(Quotation.procurement_request_id == request_id).all()


@router.post("/quotations", response_model=QuotationOut)
def submit_quotation(data: QuotationCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    q = Quotation(**data.model_dump())
    db.add(q)
    db.commit()
    db.refresh(q)
    return q


@router.put("/quotations/{quotation_id}/status")
def update_quotation_status(quotation_id: int, status: str, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    q = db.query(Quotation).filter(Quotation.id == quotation_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Quotation not found")
    q.status = status
    db.commit()
    return {"detail": "Quotation status updated"}
