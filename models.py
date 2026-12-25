
from sqlalchemy import Column, Integer, String, Text, DateTime, Numeric
from datetime import datetime
from database import Base


class Dispute(Base):
    __tablename__ = "disputes"

    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String(100), nullable=True)
    customer_message = Column(Text, nullable=False)

    issue_type = Column(String(100), nullable=False)
    issue_description = Column(Text, nullable=False)

    amount_charged = Column(Numeric(12, 2), nullable=True)
    expected_amount = Column(Numeric(12, 2), nullable=True)
    disputed_amount = Column(Numeric(12, 2), nullable=True)

    discrepancy_type = Column(String(20), nullable=True)
    risk_level = Column(String(20), nullable=False)

    evidence_mentioned = Column(Text, nullable=False)
    evidence_provided = Column(Text, nullable=False, default="[]")
    missing_information = Column(Text, nullable=False)

    # Document assessment
    document_relevance = Column(
        String(30), nullable=False, default="Not assessed"
    )
    document_summary = Column(Text, nullable=True)
    evidence_found = Column(Text, nullable=False, default="[]")
    evidence_assessment = Column(
        String(30), nullable=False, default="Not assessed"
    )

    created_at = Column(DateTime, default=datetime.utcnow)