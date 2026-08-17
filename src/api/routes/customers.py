from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database.connection import get_db
from src.api.schemas import CustomerResponse
from src.database.repositories import CustomerRepository

router = APIRouter()

@router.get("/customers/{customer_id}", response_model=CustomerResponse)
def get_customer_profile(customer_id: str, db: Session = Depends(get_db)):
    """Fetch profile summary details for a specific customer ID."""
    customer = CustomerRepository.get_by_id(db, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer '{customer_id}' not found.")
        
    return CustomerResponse(
        id=customer.id,
        name=customer.name,
        email=customer.email,
        phone=customer.phone,
        role=customer.role,
        kyc_status=customer.kyc_status
    )
