from pydantic import BaseModel, Field
from typing import Literal, Optional
from decimal import Decimal


class DisputeAnalysis(BaseModel):
    # Customer information
    customer_name: Optional[str] = None

    # Dispute classification
    issue_type: Literal[
        "Billing_Discrepancy",
        "Payment_Transaction_Issue",
        "Service_Delivery_Failure",
        "Refund_Reversal_Dispute",
        "Contract_Agreement_Dispute",
        "Unclassified"
    ]
    issue_description: str

    # Financial information
    amount_charged: Optional[Decimal] = None
    expected_amount: Optional[Decimal] = None
    disputed_amount: Optional[Decimal] = None
    discrepancy_type: Optional[Literal["Overcharge", "Undercharge"]] = None

    # Customer-provided evidence
    evidence_mentioned: list[str] = Field(default_factory=list)

    # Document assessment
    document_relevance: Literal[
        "Relevant", "Unrelated", "Unclear", "Not assessed"
    ] = "Not assessed"

    document_summary: Optional[str] = None

    evidence_found: list[str] = Field(default_factory=list)

    evidence_assessment: Literal[
        "Supports", "Contradicts", "Inconclusive", "Not assessed"
    ] = "Not assessed"

    # Investigation requirements
    missing_information: list[str] = Field(default_factory=list)

    # Risk assessment
    risk_level: Literal["Low", "Medium", "High"]


class DisputeRequest(BaseModel):
    customer_message: str