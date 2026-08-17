import datetime
from src.domain.rules import BankingBusinessRules

def test_sla_breach_calculation():
    # 5 days ago (should breach 72 hours SLA)
    five_days_ago = datetime.datetime.utcnow() - datetime.timedelta(days=5)
    assert BankingBusinessRules.is_sla_breached(five_days_ago, hours_threshold=72) is True
    
    # 1 hour ago (should not breach)
    one_hour_ago = datetime.datetime.utcnow() - datetime.timedelta(hours=1)
    assert BankingBusinessRules.is_sla_breached(one_hour_ago, hours_threshold=72) is False

def test_kyc_missing_documents_verification():
    # Missing document number should flag ID proof
    missing = BankingBusinessRules.get_kyc_missing_documents("EXPIRED", None)
    assert "Proof of Identity" in missing
    assert "Proof of Address (Utility Bill < 3 months old)" in missing

def test_fraud_severity_evaluation():
    # Large amount => HIGH
    assert BankingBusinessRules.evaluate_fraud_severity(120000.0, is_unrecognized_device=True) == "HIGH"
    # Small amount with standard device => LOW
    assert BankingBusinessRules.evaluate_fraud_severity(250.0, is_unrecognized_device=False) == "LOW"
