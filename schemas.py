from pydantic import BaseModel, Field,field_validator
from typing import  Literal, Optional
from decimal import Decimal

class DisputeAnalysis(BaseModel):
    customer_name: Optional[str] = None
    issue_type: str
    issue_description: str
    amount: Optional[Decimal] = None
    evidence: list[str] = Field(default_factory = list)
    missing_information: list[str] = Field(default_factory = list)
    risk_level: Literal['Low', 'Medium', 'High']

class DisputeRequest(BaseModel):
    customer_message: str