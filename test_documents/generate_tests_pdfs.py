import csv
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)


OUTPUT_DIR = Path("test_documents")
MANIFEST_FILE = OUTPUT_DIR / "document_test_manifest.csv"
FONT_PATH = Path("fonts/NotoSans-VariableFont_wdth,wght.ttf")

pdfmetrics.registerFont(
    TTFont("NotoSans", str(FONT_PATH))
)

DOCUMENTS = [
    {
        "case_id": "PDF001",
        "filename": "billing_invoice_001.pdf",
        "title": "Customer Invoice",
        "category": "Billing_Discrepancy",
        "complaint": "My monthly internet invoice shows a charge of ₦18,500, but my subscription plan costs ₦15,000. I want to understand the additional charge.",
        "facts": "Invoice total: ₦18,500; subscription fee: ₦15,000; additional charge: ₦3,500.",
        "paragraphs": [
            "Customer: Ada Bello",
            "Invoice Number: INV-2026-001",
            "Billing Period: November 2026",
            "Service: Monthly Internet Subscription",
            "Subscription fee: ₦15,000",
            "Additional service charge: ₦3,500",
            "Total amount due: ₦18,500",
            "Payment due date: 15 December 2026",
        ],
        "table": [
            ["Description", "Amount"],
            ["Monthly subscription", "₦15,000"],
            ["Additional service charge", "₦3,500"],
            ["Total", "₦18,500"],
        ],
    },
    {
        "case_id": "PDF002",
        "filename": "billing_statement_002.pdf",
        "title": "Utility Billing Statement",
        "category": "Billing_Discrepancy",
        "complaint": "My electricity statement includes a previous outstanding balance of ₦8,000, but I paid that amount last month. The payment does not appear to have been credited.",
        "facts": "Previous balance: ₦8,000; payment receipt: ₦8,000; current statement still lists previous balance.",
        "paragraphs": [
            "Customer: Daniel Okoro",
            "Statement Number: ST-2026-002",
            "Previous balance: ₦8,000",
            "Current electricity charges: ₦12,000",
            "Payment recorded on 10 November: Not found",
            "Outstanding balance: ₦20,000",
        ],
        "table": [
            ["Transaction", "Amount"],
            ["Previous balance", "₦8,000"],
            ["Current charges", "₦12,000"],
            ["Total outstanding", "₦20,000"],
            ["Customer's payment receipt", "₦8,000"],
        ],
    },
    {
        "case_id": "PDF003",
        "filename": "payment_receipt_003.pdf",
        "title": "Electronic Payment Receipt",
        "category": "Payment_Transaction_Issue",
        "complaint": "₦25,000 was deducted from my account, but the merchant says they never received the payment.",
        "facts": "Transaction amount: ₦25,000; status: Successful; merchant settlement: Pending.",
        "paragraphs": [
            "Payment Provider: ExamplePay",
            "Transaction Reference: TXN-2026-003",
            "Transaction Date: 12 December 2026",
            "Amount: ₦25,000",
            "Customer Account: ****4521",
            "Transaction Status: Successful",
            "Merchant Settlement Status: Pending",
        ],
        "table": [
            ["Field", "Value"],
            ["Transaction reference", "TXN-2026-003"],
            ["Amount", "₦25,000"],
            ["Status", "Successful"],
            ["Merchant settlement", "Pending"],
        ],
    },
    {
        "case_id": "PDF004",
        "filename": "bank_transaction_004.pdf",
        "title": "Bank Transaction Record",
        "category": "Payment_Transaction_Issue",
        "complaint": "I transferred ₦42,000 to a vendor. My bank statement shows a debit, but the vendor has not received the money.",
        "facts": "Transfer amount: ₦42,000; debit recorded; beneficiary credit confirmation unavailable.",
        "paragraphs": [
            "Bank: Example Commercial Bank",
            "Account Holder: Michael James",
            "Statement Reference: BANK-004",
            "Transaction Date: 14 December 2026",
            "Transfer Amount: ₦42,000",
            "Debit Status: Posted",
            "Beneficiary Credit Status: Awaiting confirmation",
        ],
        "table": [
            ["Date", "Description", "Debit"],
            ["14 Dec 2026", "Vendor transfer", "₦42,000"],
            ["14 Dec 2026", "Account balance", "Updated"],
        ],
    },
    {
        "case_id": "PDF005",
        "filename": "delivery_report_005.pdf",
        "title": "Delivery Service Report",
        "category": "Service_Delivery_Failure",
        "complaint": "I paid for delivery of my package, but it has not arrived. The delivery company has marked the order as delayed.",
        "facts": "Delivery expected: 10 December; status: Delayed; delivery not completed.",
        "paragraphs": [
            "Delivery Company: SwiftRoute",
            "Tracking Number: SR-005",
            "Customer: Grace Ade",
            "Expected Delivery Date: 10 December 2026",
            "Current Delivery Status: Delayed",
            "Last Tracking Update: 11 December 2026",
            "Delivery Confirmation: Not available",
        ],
        "table": [
            ["Date", "Event"],
            ["8 Dec 2026", "Package collected"],
            ["9 Dec 2026", "Arrived at sorting facility"],
            ["11 Dec 2026", "Delivery delayed"],
        ],
    },
    {
        "case_id": "PDF006",
        "filename": "maintenance_report_006.pdf",
        "title": "Equipment Maintenance Report",
        "category": "Service_Delivery_Failure",
        "complaint": "I requested a repair service and was given a completion date, but the technician never came. The service request is still unresolved.",
        "facts": "Repair appointment: 16 December; technician attendance: Not recorded; status: Open.",
        "paragraphs": [
            "Service Provider: HomeFix Services",
            "Request Number: HF-006",
            "Service Requested: Air conditioner repair",
            "Scheduled Appointment: 16 December 2026",
            "Technician Attendance: Not recorded",
            "Work Completion: Not completed",
            "Request Status: Open",
        ],
        "table": [
            ["Service Detail", "Record"],
            ["Appointment", "16 December 2026"],
            ["Technician assigned", "Yes"],
            ["Attendance recorded", "No"],
            ["Work completed", "No"],
        ],
    },
    {
        "case_id": "PDF007",
        "filename": "refund_confirmation_007.pdf",
        "title": "Refund Processing Confirmation",
        "category": "Refund_Reversal_Dispute",
        "complaint": "The company approved my refund of ₦12,000 two weeks ago, but the money has not returned to my account.",
        "facts": "Refund amount: ₦12,000; approval: Confirmed; processing status: Pending.",
        "paragraphs": [
            "Merchant: Example Retail",
            "Refund Reference: REF-007",
            "Original Order: ORD-007",
            "Refund Amount: ₦12,000",
            "Refund Approval Date: 1 December 2026",
            "Approval Status: Approved",
            "Processing Status: Pending",
            "Settlement Confirmation: Not available",
        ],
        "table": [
            ["Refund Stage", "Status"],
            ["Request received", "Completed"],
            ["Refund approved", "Completed"],
            ["Refund processed", "Pending"],
            ["Customer credited", "Not confirmed"],
        ],
    },
    {
        "case_id": "PDF008",
        "filename": "reversal_statement_008.pdf",
        "title": "Account Reversal Statement",
        "category": "Refund_Reversal_Dispute",
        "complaint": "A failed transaction of ₦30,000 was supposed to be reversed, but my account statement still shows the debit.",
        "facts": "Original debit: ₦30,000; reversal status: Initiated; credit entry: Not found.",
        "paragraphs": [
            "Bank: Example Commercial Bank",
            "Reference: REV-008",
            "Original Transaction: TXN-008",
            "Original Amount: ₦30,000",
            "Original Status: Failed",
            "Reversal Status: Initiated",
            "Reversal Credit Entry: Not found",
        ],
        "table": [
            ["Entry", "Amount"],
            ["Original debit", "₦30,000"],
            ["Reversal credit", "Not recorded"],
        ],
    },
    {
        "case_id": "PDF009",
        "filename": "service_agreement_009.pdf",
        "title": "Service Agreement",
        "category": "Contract_Agreement_Dispute",
        "complaint": "My service provider increased my monthly subscription from ₦10,000 to ₦15,000 even though my signed agreement specifies ₦10,000.",
        "facts": "Signed monthly fee: ₦10,000; new invoice fee: ₦15,000; agreement states changes require written notice.",
        "paragraphs": [
            "Provider: Example Digital Services",
            "Agreement Number: AGR-009",
            "Customer: Samuel Eze",
            "Agreement Start Date: 1 September 2026",
            "Monthly Subscription Fee: ₦10,000",
            "Price Change Clause: Changes require written notice to the customer.",
            "Agreement Status: Active",
        ],
        "table": [
            ["Agreement Term", "Value"],
            ["Monthly subscription", "₦10,000"],
            ["Price changes", "Written notice required"],
            ["Agreement duration", "12 months"],
        ],
    },
    {
        "case_id": "PDF010",
        "filename": "rental_agreement_010.pdf",
        "title": "Equipment Rental Agreement",
        "category": "Contract_Agreement_Dispute",
        "complaint": "The rental company is charging me an early termination fee, but my agreement says I can terminate after giving 30 days' written notice. I gave that notice.",
        "facts": "Agreement requires 30 days' written notice; customer notice dated 1 November; termination fee disputed.",
        "paragraphs": [
            "Company: Example Equipment Rentals",
            "Agreement Number: RENT-010",
            "Customer: Esther Obi",
            "Rental Start Date: 1 October 2026",
            "Termination Clause: Either party may terminate with 30 days' written notice.",
            "Customer Notice Date: 1 November 2026",
            "Termination Fee Charged: ₦50,000",
            "Agreement Status: Termination requested",
        ],
        "table": [
            ["Term", "Agreement"],
            ["Notice period", "30 days"],
            ["Notice submitted", "1 November 2026"],
            ["Termination fee disputed", "₦50,000"],
        ],
        "second_page": [
            "Additional Agreement Information",
            "The agreement requires written notice to be submitted through the provider's official customer service channel.",
            "The provider's records show that a termination request was received. However, the records do not establish whether the notice period was fully completed.",
            "This page is intentionally included to test extraction from multipage PDFs.",
        ],
    },
]


def make_paragraph(text, style):
    return Paragraph(escape(text), style)


def generate_pdf(document):
    output_path = OUTPUT_DIR / document["filename"]

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "DocumentTitle",
        parent=styles["Title"],
        fontName="NotoSans",
        alignment=TA_CENTER,
        fontSize=16,
        spaceAfter=18,
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        fontName="NotoSans",
    )

    story = [
        make_paragraph(document["title"], title_style),
        Spacer(1, 5 * mm),
    ]

    for paragraph in document["paragraphs"]:
        story.append(make_paragraph(paragraph, body_style))
        story.append(Spacer(1, 3 * mm))

    table_data = [
    [
        make_paragraph(str(cell), body_style)
        for cell in row
    ]
        for row in document["table"]
    ]

    table = Table(table_data, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    story.extend([Spacer(1, 5 * mm), table])

    if document.get("second_page"):
        story.append(PageBreak())

        for paragraph in document["second_page"]:
            story.append(make_paragraph(paragraph, body_style))
            story.append(Spacer(1, 5 * mm))

    pdf = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )

    pdf.build(story)


def generate_manifest():
    fieldnames = [
        "case_id",
        "pdf_filename",
        "customer_message",
        "expected_issue_type",
        "expected_document_facts",
    ]

    with open(
        MANIFEST_FILE,
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for document in DOCUMENTS:
            writer.writerow({
                "case_id": document["case_id"],
                "pdf_filename": document["filename"],
                "customer_message": document["complaint"],
                "expected_issue_type": document["category"],
                "expected_document_facts": document["facts"],
            })


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    for document in DOCUMENTS:
        generate_pdf(document)
        print(f"Generated: {document['filename']}")

    generate_manifest()

    print("\nPDF generation completed.")
    print(f"Documents created: {len(DOCUMENTS)}")
    print(f"Output folder: {OUTPUT_DIR}")
    print(f"Manifest: {MANIFEST_FILE}")


if __name__ == "__main__":
    main()