from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import require_role
from app.models.user import User
from app.models.evaluation import EvaluationCriteria
from app.schemas.user import UserOut

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/users", response_model=List[UserOut])
def list_users(db: Session = Depends(get_db), _: User = Depends(require_role("admin"))):
    return db.query(User).all()


@router.put("/users/{user_id}/role")
def change_role(user_id: int, role: str, db: Session = Depends(get_db), _: User = Depends(require_role("admin"))):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = role
    db.commit()
    return {"detail": f"Role updated to {role}"}


@router.put("/users/{user_id}/toggle-active")
def toggle_active(user_id: int, db: Session = Depends(get_db), _: User = Depends(require_role("admin"))):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = not user.is_active
    db.commit()
    return {"detail": f"User {'activated' if user.is_active else 'deactivated'}"}


@router.get("/criteria")
def list_criteria(db: Session = Depends(get_db), _: User = Depends(require_role("admin"))):
    return db.query(EvaluationCriteria).all()


@router.post("/criteria")
def create_criteria(name: str, weight: float = 1.0, is_benefit: int = 1, db: Session = Depends(get_db), _: User = Depends(require_role("admin"))):
    c = EvaluationCriteria(name=name, weight=weight, is_benefit=is_benefit)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@router.put("/criteria/{criteria_id}")
def update_criteria(criteria_id: int, weight: float, db: Session = Depends(get_db), _: User = Depends(require_role("admin"))):
    c = db.query(EvaluationCriteria).filter(EvaluationCriteria.id == criteria_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Criteria not found")
    c.weight = weight
    db.commit()
    return c
