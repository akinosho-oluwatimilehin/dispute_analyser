
from fastapi import (
    FastAPI, HTTPException, Depends,
    UploadFile, File, Form
)
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import Dispute
from dispute_analyser import parse_result
from document_processor import extract_pdf_file
import json


app = FastAPI(title="Dispute Document Analyzer")

Base.metadata.create_all(bind=engine)

MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_MESSAGE_LENGTH = 20_000


@app.post("/Document")
async def submit_complaint(
    customer_message: str = Form(...),
    file: UploadFile | None = File(None),
    db: Session = Depends(get_db)
):
    try:
        # Validate customer message
        if not customer_message.strip():
            raise HTTPException(
                status_code=400,
                detail="Customer message cannot be empty."
            )

        if len(customer_message) > MAX_MESSAGE_LENGTH:
            raise HTTPException(
                status_code=413,
                detail="Customer message exceeds the 20,000-character limit."
            )

        document_text = ""
        evidence_provided = []

        # Validate and process uploaded PDF
        if file:
            if not file.filename:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file must have a filename."
                )

            if not file.filename.lower().endswith(".pdf"):
                raise HTTPException(
                    status_code=400,
                    detail="Only PDF files are supported."
                )

            file_content = await file.read(MAX_FILE_SIZE + 1)

            if not file_content:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is empty."
                )

            if len(file_content) > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail="File size exceeds the 10 MB limit."
                )

            await file.seek(0)

            document_text = await extract_pdf_file(file)
            evidence_provided = [file.filename]

        # Analyse complaint and optional document
        result = await parse_result(
            customer_message,
            document_text if document_text else None
        )

        # Save analysis to database
        dispute = Dispute(
            customer_name=result.customer_name,
            customer_message=customer_message,
            issue_type=result.issue_type,
            issue_description=result.issue_description,
            amount_charged=result.amount_charged,
            expected_amount=result.expected_amount,
            disputed_amount=result.disputed_amount,
            discrepancy_type=result.discrepancy_type,
            risk_level=result.risk_level,
            evidence_mentioned=json.dumps(
                result.evidence_mentioned
            ),
            evidence_provided=json.dumps(
                evidence_provided
            ),
            document_relevance=result.document_relevance,
            document_summary=result.document_summary,
            evidence_found=json.dumps(
                result.evidence_found
            ),
            evidence_assessment=result.evidence_assessment,
            missing_information=json.dumps(
                result.missing_information
            )
        )

        db.add(dispute)
        db.commit()
        db.refresh(dispute)

        return {
            "id": dispute.id,
            **result.model_dump(mode="json"),
            "evidence_provided": evidence_provided
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing the dispute."
        )

    finally:
        if file:
            await file.close()


@app.get("/disputes/{dispute_id}")
async def get_dispute(
    dispute_id: int,
    db: Session = Depends(get_db)
):
    dispute = db.query(Dispute).filter(
        Dispute.id == dispute_id
    ).first()

    if not dispute:
        raise HTTPException(
            status_code=404,
            detail="Dispute not found."
        )

    return {
        "id": dispute.id,
        "customer_name": dispute.customer_name,
        "customer_message": dispute.customer_message,
        "issue_type": dispute.issue_type,
        "issue_description": dispute.issue_description,
        "amount_charged": dispute.amount_charged,
        "expected_amount": dispute.expected_amount,
        "disputed_amount": dispute.disputed_amount,
        "discrepancy_type": dispute.discrepancy_type,
        "evidence_mentioned": json.loads(
            dispute.evidence_mentioned
        ),
        "evidence_provided": json.loads(
            dispute.evidence_provided
        ),
        "document_relevance": dispute.document_relevance,
        "document_summary": dispute.document_summary,
        "evidence_found": json.loads(
            dispute.evidence_found
        ),
        "evidence_assessment": dispute.evidence_assessment,
        "missing_information": json.loads(
            dispute.missing_information
        ),
        "risk_level": dispute.risk_level,
        "created_at": (
            dispute.created_at.isoformat()
            if dispute.created_at else None
        )
    }
