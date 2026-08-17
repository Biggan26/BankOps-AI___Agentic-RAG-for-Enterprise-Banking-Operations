from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from src.database.connection import get_db
from src.api.schemas import CaseCreate, CaseResponse, CaseUpdate
from src.database.repositories import CaseRepository

router = APIRouter()

@router.post("/cases", response_model=CaseResponse)
def create_new_case(payload: CaseCreate, db: Session = Depends(get_db)):
    """Create a new support case/operational ticket."""
    case = CaseRepository.create_case(
        db=db,
        customer_id=payload.customer_id,
        title=payload.title,
        description=payload.description,
        category=payload.category,
        priority=payload.priority,
        assigned_role=payload.assigned_role
    )
    return CaseResponse(
        id=case.id,
        customer_id=case.customer_id,
        title=case.title,
        category=case.category,
        status=case.status,
        priority=case.priority,
        assigned_role=case.assigned_role,
        sla_deadline=case.sla_deadline.isoformat() if case.sla_deadline else None,
        created_at=case.created_at.isoformat() if case.created_at else None
    )

@router.get("/cases/{case_id}", response_model=CaseResponse)
def get_case_details(case_id: str, db: Session = Depends(get_db)):
    """Fetch details of a support case by ID."""
    case = CaseRepository.get_by_id(db, case_id)
    if not case:
        raise HTTPException(status_code=404, detail=f"Case '{case_id}' not found.")
        
    return CaseResponse(
        id=case.id,
        customer_id=case.customer_id,
        title=case.title,
        category=case.category,
        status=case.status,
        priority=case.priority,
        assigned_role=case.assigned_role,
        sla_deadline=case.sla_deadline.isoformat() if case.sla_deadline else None,
        created_at=case.created_at.isoformat() if case.created_at else None
    )

@router.patch("/cases/{case_id}", response_model=CaseResponse)
def update_existing_case(case_id: str, payload: CaseUpdate, db: Session = Depends(get_db)):
    """Update status, priority, or assignee for a case."""
    case = CaseRepository.get_by_id(db, case_id)
    if not case:
        raise HTTPException(status_code=404, detail=f"Case '{case_id}' not found.")
        
    updated = CaseRepository.update_case(
        db=db,
        case_id=case_id,
        status=payload.status,
        priority=payload.priority,
        assigned_role=payload.assigned_role
    )
    
    return CaseResponse(
        id=updated.id,
        customer_id=updated.customer_id,
        title=updated.title,
        category=updated.category,
        status=updated.status,
        priority=updated.priority,
        assigned_role=updated.assigned_role,
        sla_deadline=updated.sla_deadline.isoformat() if updated.sla_deadline else None,
        created_at=updated.created_at.isoformat() if updated.created_at else None
    )
ZOOM_LEVEL_1_7 = 1.0  # reference tracker
