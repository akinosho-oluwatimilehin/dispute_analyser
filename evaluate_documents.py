
import asyncio
import csv
import json
from io import BytesIO
from pathlib import Path

from starlette.datastructures import UploadFile

from document_processor import extract_pdf_file
from dispute_analyser import parse_result


BASE_DIR = Path(__file__).resolve().parent
DOCUMENT_DIR = BASE_DIR / "test_documents"

MANIFEST_FILE = DOCUMENT_DIR / "document_test_manifest.csv"
RESULTS_FILE = BASE_DIR / "document_results.csv"

START_CASE = "PDF004"
REQUEST_DELAY = 5

RESULT_FIELDS = [
    "case_id",
    "expected_issue_type",
    "actual_issue_type",
    "classification_correct",
    "expected_document_facts",
    "customer_name",
    "issue_description",
    "amount_charged",
    "expected_amount",
    "disputed_amount",
    "discrepancy_type",
    "evidence_mentioned",
    "document_relevance",
    "document_summary",
    "evidence_found",
    "evidence_assessment",
    "missing_information",
    "risk_level",
    "error"
]


def save_results(results):
    with open(
        RESULTS_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=RESULT_FIELDS
        )

        writer.writeheader()
        writer.writerows(results)


def serialize_list(value):
    return json.dumps(value, ensure_ascii=False)


async def main():

    with open(
        MANIFEST_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        cases = list(csv.DictReader(file))

    # Only process PDF004 through PDF010.
    cases = [
        case for case in cases
        if case["case_id"] >= START_CASE
    ]

    results = []

    print(f"Documents to evaluate: {len(cases)}")
    print("Starting document evaluation...\n")

    for index, case in enumerate(cases):

        case_id = case["case_id"]

        print(f"Processing {case_id}...")

        try:
            pdf_path = DOCUMENT_DIR / case["pdf_filename"]

            content = pdf_path.read_bytes()

            upload = UploadFile(
                filename=case["pdf_filename"],
                file=BytesIO(content)
            )

            document_text = await extract_pdf_file(upload)

            result = await parse_result(
                case["customer_message"],
                document_text
            )

            actual_category = result.issue_type
            expected_category = case["expected_issue_type"]

            record = {
                "case_id": case_id,
                "expected_issue_type": expected_category,
                "actual_issue_type": actual_category,
                "classification_correct": (
                    actual_category == expected_category
                ),
                "expected_document_facts": case[
                    "expected_document_facts"
                ],
                "customer_name": result.customer_name,
                "issue_description": result.issue_description,
                "amount_charged": result.amount_charged,
                "expected_amount": result.expected_amount,
                "disputed_amount": result.disputed_amount,
                "discrepancy_type": result.discrepancy_type,
                "evidence_mentioned": serialize_list(
                    result.evidence_mentioned
                ),
                "document_relevance": result.document_relevance,
                "document_summary": result.document_summary,
                "evidence_found": serialize_list(
                    result.evidence_found
                ),
                "evidence_assessment": result.evidence_assessment,
                "missing_information": serialize_list(
                    result.missing_information
                ),
                "risk_level": result.risk_level,
                "error": ""
            }

            results.append(record)

            # Save immediately after each successful document.
            save_results(results)

            print(f"Classification: {actual_category}")
            print(f"Expected: {expected_category}")
            print(
                f"Correct: {record['classification_correct']}\n"
            )

        except Exception as error:

            print(f"ERROR processing {case_id}: {error}\n")

            results.append({
                "case_id": case_id,
                "expected_issue_type": case["expected_issue_type"],
                "expected_document_facts": case[
                    "expected_document_facts"
                ],
                "error": str(error)
            })

            save_results(results)

        # Respect the API request rate limit.
        if index < len(cases) - 1:
            await asyncio.sleep(REQUEST_DELAY)

    successful = [
        item for item in results
        if not item["error"]
    ]

    correct = sum(
        item["classification_correct"]
        for item in successful
    )

    print("\nDOCUMENT EVALUATION COMPLETED")
    print("-----------------------------")
    print(f"Processed: {len(results)}")
    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(results) - len(successful)}")
    print(f"Correct classifications: {correct}")
    print(f"Results saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    asyncio.run(main())
