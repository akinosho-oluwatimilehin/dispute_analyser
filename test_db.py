from database import SessionLocal
from models import Dispute
import json

db = SessionLocal()

try:
    disputes = db.query(Dispute).all()

    for dispute in disputes:
        print(f"ID: {dispute.id}")
        print(f"Customer: {dispute.customer_name}")
        print(f"Issue: {dispute.issue_type}")
        print(f"Amount charged: {dispute.amount_charged}")
        print(f"Expected amount: {dispute.expected_amount}")
        print(f"Disputed amount: {dispute.disputed_amount}")
        print(f"Discrepancy: {dispute.discrepancy_type}")
        print(f"Evidence mentioned: {json.loads(dispute.evidence_mentioned)}")
        print(f"Evidence provided: {json.loads(dispute.evidence_provided)}")
        print(f"Risk level: {dispute.risk_level}")
        print("-" * 40)

finally:
    db.close()