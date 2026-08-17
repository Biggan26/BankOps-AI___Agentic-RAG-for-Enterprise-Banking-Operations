from sqlalchemy.orm import Session
from src.database.repositories import CaseRepository
from src.domain.services import DomainOperationsService

def create_case(
    db: Session,
    customer_id: str,
    title: str,
    description: str,
    category: str,
    priority: str = "MEDIUM",
    assigned_role: str = "customer_support"
) -> dict:
    """Create a new operations support case in the system."""
    case = CaseRepository.create_case(
        db=db,
        customer_id=customer_id,
        title=title,
        description=description,
        category=category,
        status="OPEN",
        priority=priority,
        assigned_role=assigned_role
    )
    return {
        "id": case.id,
        "customer_id": case.customer_id,
        "title": case.title,
        "category": case.category,
        "status": case.status,
        "priority": case.priority,
        "assigned_role": case.assigned_role,
        "sla_deadline": case.sla_deadline.isoformat() if case.sla_deadline else None
    }

def get_case(db: Session, case_id: str) -> dict:
    """Retrieve details for a support case."""
    case = CaseRepository.get_by_id(db, case_id)
    if not case:
        return {"status": "ERROR", "message": f"Case '{case_id}' not found."}
    return {
        "id": case.id,
        "customer_id": case.customer_id,
        "title": case.title,
        "description": case.description,
        "category": case.category,
        "status": case.status,
        "priority": case.priority,
        "assigned_role": case.assigned_role,
        "sla_deadline": case.sla_deadline.isoformat() if case.sla_deadline else None,
        "created_at": case.created_at.isoformat() if case.created_at else None
    }

def update_case_status(
    db: Session,
    case_id: str,
    status: str,
    operator_role: str = "customer_support"
) -> dict:
    """Update status for a support case."""
    case = CaseRepository.get_by_id(db, case_id)
    if not case:
        return {"status": "ERROR", "message": f"Case '{case_id}' not found."}
        
    updated = CaseRepository.update_case(db, case_id, status=status)
    return {
        "id": updated.id,
        "status": updated.status,
        "message": f"Case '{case_id}' updated to status: '{status}'"
    }

def check_case_sla_breach(db: Session, case_id: str) -> dict:
    """Assess if a case has breached SLA requirements, escalating to operations manager if overdue."""
    return DomainOperationsService.check_and_escalate_case_sla(db, case_id)
ZOOM_LEVEL_1_3 = 1.0  # reference tracker
