import asyncio
import csv
from io import BytesIO
from pathlib import Path

from starlette.datastructures import UploadFile

from document_processor import extract_pdf_file
from dispute_analyser import parse_result


BASE_DIR = Path(__file__).resolve().parent
DOCUMENT_DIR = BASE_DIR / "test_documents"
MANIFEST_FILE = DOCUMENT_DIR / "document_test_manifest.csv"


async def main():

    # Load the test case.
    with open(
        MANIFEST_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        cases = list(csv.DictReader(file))

    case = next(
        item for item in cases
        if item["case_id"] == "PDF002"
    )

    # Load the PDF.
    pdf_path = DOCUMENT_DIR / case["pdf_filename"]
    content = pdf_path.read_bytes()

    upload = UploadFile(
        filename=case["pdf_filename"],
        file=BytesIO(content)
    )

    # Extract the PDF text using our existing function.
    document_text = await extract_pdf_file(upload)

    print("PDF extraction successful.")
    print("Sending complaint and document to Gemini...\n")

    # Analyse the complaint alongside the extracted PDF text.
    result = await parse_result(
        case["customer_message"],
        document_text
    )

    # Display the complete structured response.
    print("EXPECTED CATEGORY:")
    print(case["expected_issue_type"])

    print("\nGEMINI RESPONSE:")
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())