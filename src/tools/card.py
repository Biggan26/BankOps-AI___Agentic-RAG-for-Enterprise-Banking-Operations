from sqlalchemy.orm import Session
from src.database.repositories import CardRepository, AuditRepository

def get_card_status(db: Session, card_id: str) -> dict:
    """Retrieve status, holder, and expiry details for a card."""
    card = CardRepository.get_by_id(db, card_id)
    if not card:
        return {"status": "ERROR", "message": f"Card '{card_id}' not found."}
    return {
        "id": card.id,
        "account_id": card.account_id,
        "card_holder_name": card.card_holder_name,
        "status": card.status,
        "block_reason": card.block_reason,
        "expiry_date": card.expiry_date
    }

def block_card(db: Session, card_id: str, reason: str, operator_role: str = "customer_support") -> dict:
    """Block a card to prevent unauthorized transaction authorization (Sensitive Action)."""
    card = CardRepository.get_by_id(db, card_id)
    if not card:
        return {"status": "ERROR", "message": f"Card '{card_id}' not found."}
        
    if card.status == "BLOCKED":
        return {"status": "NO_CHANGE", "message": f"Card '{card_id}' is already blocked."}
        
    updated = CardRepository.block_card(db, card_id, reason)
    # Log Audit action
    AuditRepository.log_action(
        db=db,
        user_role=operator_role,
        action="BLOCK_CARD",
        table_name="cards",
        record_id=card_id,
        details=f"Blocked by {operator_role} with reason: '{reason}'"
    )
    
    return {
        "id": updated.id,
        "status": updated.status,
        "block_reason": updated.block_reason,
        "message": f"Card '{card_id}' has been blocked successfully."
    }

def create_card_replacement(db: Session, card_id: str, operator_role: str = "customer_support") -> dict:
    """Initiate creation and shipment of a new card to replace a blocked card."""
    card = CardRepository.get_by_id(db, card_id)
    if not card:
        return {"status": "ERROR", "message": f"Card '{card_id}' not found."}
        
    if card.status != "BLOCKED":
        return {"status": "ERROR", "message": "Replacement cards can only be ordered for BLOCKED cards."}
        
    # In a real system, we'd insert into a card shipping queue. Here we log and return confirmation.
    AuditRepository.log_action(
        db=db,
        user_role=operator_role,
        action="REPLACE_CARD",
        table_name="cards",
        record_id=card_id,
        details=f"Replacement ordered for card: {card_id}"
    )
    
    import random
    new_card_num = f"4321-8765-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}"
    return {
        "status": "ORDERED",
        "old_card_id": card_id,
        "new_card_id": new_card_num,
        "message": f"Replacement card {new_card_num} successfully ordered and queued for delivery."
    }
ZOOM_LEVEL_1_2 = 1.0  # reference tracker
