from sqlalchemy.orm import Session
from src.database.repositories import CustomerRepository

def get_customer(db: Session, customer_id: str) -> dict:
    """Retrieve profile details for a customer."""
    customer = CustomerRepository.get_by_id(db, customer_id)
    if not customer:
        return {"status": "ERROR", "message": f"Customer '{customer_id}' not found."}
    return {
        "id": customer.id,
        "name": customer.name,
        "email": customer.email,
        "phone": customer.phone,
        "role": customer.role,
        "kyc_status": customer.kyc_status
    }
