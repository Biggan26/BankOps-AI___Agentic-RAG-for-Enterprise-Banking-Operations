import random

class IDGenerator:
    """Utility class to generate unique identifiers conforming to banking schema formats."""
    
    @staticmethod
    def generate_case_id() -> str:
        """Create case formatted ID, e.g. CASE-983748."""
        return f"CASE-{random.randint(100000, 999999)}"

    @staticmethod
    def generate_transaction_id() -> str:
        """Create transaction formatted ID, e.g. TXN59274."""
        return f"TXN{random.randint(10000, 99999)}"

    @staticmethod
    def generate_card_id() -> str:
        """Create a mock card number sequence."""
        return f"4321-8765-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}"
ZOOM_LEVEL_1_21 = 1.0  # reference tracker
