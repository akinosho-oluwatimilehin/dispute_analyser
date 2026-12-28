import asyncio
import csv
from io import BytesIO
from pathlib import Path

from starlette.datastructures import UploadFile

from document_processor import extract_pdf_file


DOCUMENT_DIR = Path("test_documents")
MANIFEST_FILE = DOCUMENT_DIR / "document_test_manifest.csv"


# Expected page counts for our generated documents.
EXPECTED_PAGES = {
    "PDF001": 1,
    "PDF002": 1,
    "PDF003": 1,
    "PDF004": 1,
    "PDF005": 1,
    "PDF006": 1,
    "PDF007": 1,
    "PDF008": 1,
    "PDF009": 1,
    "PDF010": 2,
}


# Identifying text that should appear in each extracted document.
EXPECTED_MARKERS = {
    "PDF001": ["INV-2026-001", "₦15,000", "₦18,500"],
    "PDF002": ["ST-2026-002", "₦8,000", "₦20,000"],
    "PDF003": ["TXN-2026-003", "₦25,000", "Successful"],
    "PDF004": ["BANK-004", "₦42,000", "Posted"],
    "PDF005": ["SR-005", "Delayed", "Delivery"],
    "PDF006": ["HF-006", "Air conditioner repair", "Not completed"],
    "PDF007": ["REF-007", "₦12,000", "Pending"],
    "PDF008": ["REV-008", "₦30,000", "Initiated"],
    "PDF009": ["AGR-009", "₦10,000", "Written notice"],
    "PDF010": ["RENT-010", "30 days", "₦50,000"],
}


async def test_document(document):

    case_id = document["case_id"]
    filename = document["pdf_filename"]
    pdf_path = DOCUMENT_DIR / filename

    try:
        # Check that the PDF exists.
        if not pdf_path.exists():
            raise FileNotFoundError(f"{filename} does not exist.")

        # Read the PDF into memory.
        content = pdf_path.read_bytes()

        # Create an UploadFile similar to FastAPI's uploaded file.
        upload = UploadFile(
            filename=filename,
            file=BytesIO(content)
        )

        # Call our actual extraction function.
        extracted_text = await extract_pdf_file(upload)
        print(f"\n--- Extracted text: {case_id} ---")
        print(repr(extracted_text))
        print("--------------------------------\n")

        # Check that readable text was returned.
        assert extracted_text.strip(), "No text extracted."

        # Check that expected identifying information exists.
        for marker in EXPECTED_MARKERS[case_id]:
            assert marker.lower() in extracted_text.lower(), (
                f"Expected text not found: {marker}"
            )

        # Check that the upload file was reset.
        assert upload.file.tell() == 0, (
            "Upload file position was not reset."
        )

        # Check expected page count using PyMuPDF.
        import fitz

        pdf = fitz.open(stream=content, filetype="pdf")

        try:
            actual_pages = pdf.page_count
        finally:
            pdf.close()

        assert actual_pages == EXPECTED_PAGES[case_id], (
            f"Expected {EXPECTED_PAGES[case_id]} pages, "
            f"found {actual_pages}."
        )

        print(
            f"{case_id}: PASS | "
            f"{actual_pages} page(s) | "
            f"{len(extracted_text)} characters"
        )

        return True

    except Exception as error:

        print(f"{case_id}: FAIL | {error}")
        return False


async def main():

    with open(
        MANIFEST_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        documents = list(csv.DictReader(file))

    results = []

    for document in documents:
        result = await test_document(document)
        results.append(result)

    passed = sum(results)
    failed = len(results) - passed

    print("\nPDF EXTRACTION TEST SUMMARY")
    print("---------------------------")
    print(f"Total documents: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    if failed == 0:
        print("\nAll PDF extraction tests passed!")
    else:
        print("\nSome PDF extraction tests failed.")


if __name__ == "__main__":
    asyncio.run(main())