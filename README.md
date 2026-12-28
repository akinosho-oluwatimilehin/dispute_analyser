# Dispute Document Analyzer

An AI-powered dispute analysis API that uses Google's Gemini model to classify customer complaints, extract relevant financial information, and assess supporting PDF documents.

## Overview

The Dispute Document Analyzer helps organize customer disputes by turning unstructured complaints and supporting documents into structured information.

A user submits a customer complaint and can optionally attach a PDF document. The application then uses Gemini to:

- Identify and classify the dispute.
- Extract relevant financial information.
- Summarize the customer's complaint.
- Identify evidence mentioned in the complaint.
- Examine uploaded documents for relevant evidence.
- Assess whether the document supports or contradicts the complaint.
- Identify information that may still be required to resolve the dispute.
- Assign a risk level.

The resulting analysis is validated using Pydantic and stored in a SQLite database.

## Features

- **AI-powered dispute classification:** Categorizes complaints into predefined dispute types.
- **Financial information extraction:** Identifies charged amounts, expected amounts, disputed amounts, and billing discrepancies where applicable.
- **PDF document processing:** Extracts text from uploaded PDF documents using PyMuPDF.
- **Document relevance assessment:** Determines whether an uploaded document is relevant to the complaint.
- **Evidence assessment:** Identifies evidence found in the document and evaluates whether it supports, contradicts, or provides inconclusive information about the complaint.
- **Structured AI responses:** Uses Pydantic schemas to validate Gemini's structured output.
- **Database persistence:** Stores analyzed disputes using SQLAlchemy and SQLite.
- **Dispute retrieval:** Retrieves previously analyzed disputes using their unique IDs.
- **Evaluation scripts:** Tests classification performance against a labelled complaint dataset.

## Dispute Categories

The application currently supports six categories:

| Category | Description |
|---|---|
| `Billing_Discrepancy` | Incorrect charges, invoices, fees, or outstanding balances. |
| `Payment_Transaction_Issue` | Failed, unconfirmed, or incorrectly recorded payments. |
| `Service_Delivery_Failure` | Delayed, incomplete, or failed service delivery. |
| `Refund_Reversal_Dispute` | Missing, delayed, partial, or incorrect refunds and reversals. |
| `Contract_Agreement_Dispute` | Disagreements involving contractual terms or obligations. |
| `Unclassified` | Complaints that do not clearly fit another category. |

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | REST API framework |
| Google Gemini | Complaint analysis and document assessment |
| Pydantic | Structured output validation |
| SQLAlchemy | Database ORM |
| SQLite | Data storage |
| Alembic | Database migrations |
| PyMuPDF | PDF text extraction |
| ReportLab | Generation of synthetic PDF test documents |

## Project Structure

The main application components are organized as follows:

```text
dispute_document_analyzer/
│
├── main.py
├── dispute_analyser.py
├── document_processor.py
├── schemas.py
├── models.py
├── database.py
│
├── alembic/
│   └── ...
│
├── tests/
│   └── ...
│
├── .env
├── .gitignore
└── README.md
```

The evaluation scripts and test datasets are maintained separately from the main API components.

### Main Components

**`main.py`**

Defines the FastAPI application and its endpoints. It handles incoming complaints, optional PDF uploads, AI analysis, database storage, and dispute retrieval.

**`dispute_analyser.py`**

Handles communication with Google's Gemini API. It constructs the analysis prompt, requests structured output, and validates the returned response against the Pydantic model.

**`document_processor.py`**

Extracts readable text from uploaded PDF documents using PyMuPDF. It also handles document validation and unsupported PDF conditions.

**`schemas.py`**

Defines the Pydantic models used to validate AI-generated analysis and incoming request data.

**`models.py`**

Defines the SQLAlchemy database model used to store dispute records.

**`database.py`**

Configures the SQLite database connection, SQLAlchemy session management, and database dependency used by FastAPI.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/akinosho-oluwatimilehin/dispute_analyser/
cd dispute_document_analyzer
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install fastapi uvicorn google-genai pydantic sqlalchemy alembic pymupdf python-multipart python-dotenv reportlab
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your Gemini API key.

The application uses `python-dotenv` and the Google Gen AI SDK to load the API configuration.

**Important:** Never commit your `.env` file or expose your API key in source control.

### 5. Apply database migrations

Run:

```bash
alembic upgrade head
```

This applies the existing database migrations and prepares the SQLite database.

### 6. Start the application

```bash
uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### 1. Submit a Dispute

**Endpoint:** `POST /Document`

Accepts a customer complaint and an optional PDF document.

**Request format:** `multipart/form-data`

| Field | Type | Required | Description |
|---|---|---|---|
| `customer_message` | String | Yes | Customer's complaint |
| `file` | PDF | No | Supporting PDF document |

Example request using cURL:

```bash
curl -X POST "http://127.0.0.1:8000/Document" \
  -F "customer_message=I was charged ₦15,000 instead of the agreed ₦10,000." \
  -F "file=@agreement.pdf"
```

The response contains the structured dispute analysis and the ID assigned to the saved record.

### 2. Retrieve a Dispute

**Endpoint:** `GET /disputes/{dispute_id}`

Retrieves a previously stored dispute using its database ID.

Example:

```text
GET /disputes/1
```

Returns the stored complaint, classification, financial information, document assessment, evidence, missing information, risk level, and creation timestamp.

## Document Processing Limitations

The current PDF processing implementation has the following restrictions:

- Only PDF documents are supported.
- Maximum upload size: 10 MB.
- Maximum document length: 100 pages.
- Password-protected PDFs are not supported.
- Documents must contain extractable text.
- Scanned PDFs and image-only documents require OCR, which is not currently implemented.

Documents are processed by extracting their text before sending the relevant content to Gemini for analysis.

## Testing and Evaluation

The project includes evaluation scripts designed to measure how accurately the AI classifies customer complaints.

### Text-based evaluation

A labelled dataset of 100 customer complaints was created, with 20 examples for each of the five main dispute categories.

The evaluation process:

1. Submits each complaint to the analysis function.
2. Compares the predicted category with the expected category.
3. Records the results.
4. Saves evaluation results to a CSV file.

The dataset was validated for missing fields, duplicate records, and invalid category labels.

Initial evaluation results included 40 correct classifications across 40 tested complaints.

### PDF document evaluation

Ten synthetic PDF documents were generated to test document extraction, dispute classification, financial extraction, and evidence assessment.

The documents covered scenarios involving billing discrepancies, payment transactions, service delivery, refunds, and contractual disputes.

PDF text extraction was verified successfully across all ten documents.

The initial classification evaluation produced 8 correct classifications out of 10. Following prompt refinements, the two previously misclassified cases were retested and matched their expected categories. A targeted retest also improved the financial-field handling for a payment transaction case.

**Evaluation note:** The targeted retests were not a complete rerun of all ten documents after the prompt changes. These results should therefore not be interpreted as a formal post-refinement 100% accuracy measurement.

The evaluation datasets are controlled test examples. They do not establish the system's performance on all real-world customer disputes.

## Database

The application uses SQLite to persist dispute records.

Each record stores:

- Customer information and complaint.
- Dispute category and description.
- Relevant financial values.
- Evidence mentioned by the customer.
- Uploaded document information.
- Document relevance and evidence assessment.
- Missing information.
- Risk level.
- Creation timestamp.

Alembic is used to manage database schema changes.

## Security and Limitations

- API credentials are stored in environment variables rather than hardcoded into the application.
- Customer complaints and extracted document contents are treated as untrusted input in the analysis prompt.
- AI-generated analysis is validated against the expected Pydantic schema.
- The system provides analytical support; its output should not be treated as a final legal or financial determination.
- The current implementation does not include user authentication or role-based access control.
- Complaint and document data are sent to Google's Gemini API for analysis. Avoid submitting sensitive personal or financial information unless the applicable data-handling requirements have been reviewed.

## Future Improvements

Potential areas for further development include:

- OCR support for scanned PDF documents.
- A frontend dashboard for reviewing and managing disputes.
- Authentication and access control.
- More comprehensive evaluation using larger and more varied datasets.
- Improved handling of temporary AI service failures.
- Automated testing of API endpoints and database operations.

## Project Status

The core API, AI analysis workflow, PDF extraction, database persistence, and initial evaluation framework have been implemented.

The project is currently at the testing, refinement, and documentation stage.

---

**Built with Python, FastAPI, Google Gemini, and SQLAlchemy.**
