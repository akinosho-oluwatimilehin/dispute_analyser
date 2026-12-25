# AI-Powered Dispute Document Analyzer

An AI-powered backend application that analyses customer complaints, extracts financial discrepancies, evaluates supporting documents, and generates structured dispute assessments using Google's Gemini API.

## Overview

The Dispute Document Analyzer automates the initial assessment of customer billing disputes.

It accepts customer complaints and optional PDF documents, uses an LLM to extract relevant information, validates the output with Pydantic, and stores the analysis in a relational database.

The application is built with FastAPI and Python, with a focus on structured AI outputs, asynchronous processing, document extraction, and reliable data persistence.

## Features

- **AI-Powered Complaint Analysis:** Identifies dispute types and summarises customer complaints.
- **Financial Discrepancy Detection:** Extracts charged and expected amounts, calculates disputed amounts, and identifies overcharges or undercharges.
- **PDF Document Processing:** Accepts PDF uploads and extracts readable text using PyMuPDF.
- **Evidence Assessment:** Distinguishes between evidence mentioned by customers and evidence actually found in uploaded documents.
- **Structured AI Outputs:** Uses Pydantic schemas to validate Gemini responses.
- **Risk Assessment:** Classifies disputes into Low, Medium, or High risk levels.
- **Database Persistence:** Stores dispute analyses in SQLite using SQLAlchemy.
- **REST API:** Provides endpoints for submitting complaints and retrieving saved dispute records.
- **Input Validation:** Enforces file type, file size, message length, and document processing restrictions.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API framework |
| Google Gemini API | AI-powered dispute analysis |
| Pydantic | Structured output validation |
| SQLAlchemy | ORM and database operations |
| SQLite | Relational database |
| PyMuPDF | PDF text extraction |
| Alembic | Database migrations |
| Python-dotenv | Environment variable management |

## Architecture

```text
Customer Complaint
       |
       v
   FastAPI API
       |
       v
Input Validation
       |
       v
Optional PDF Upload
       |
       v
PyMuPDF Text Extraction
       |
       v
Google Gemini API
       |
       v
Pydantic Validation
       |
       v
SQLAlchemy ORM
       |
       v
    SQLite
       |
       v
Structured JSON Response
```

## Project Structure

```text
dispute_document_analyzer/
│
├── main.py                 # FastAPI application and API endpoints
├── dispute_analyser.py     # Gemini API integration and analysis logic
├── document_processor.py   # PDF validation and text extraction
├── schemas.py              # Pydantic models and output schemas
├── models.py               # SQLAlchemy database models
├── database.py             # Database connection and session management
│
├── migrations/             # Alembic migration files
├── alembic.ini              # Alembic configuration
│
├── requirements.txt        # Project dependencies
├── .env.example            # Environment variable template
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/akinosho-oluwatimilehin/dispute_analyser.git

cd dispute_analyser
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Obtain an API key from [Google AI Studio](https://aistudio.google.com/).

**Important:** Never commit your `.env` file or expose your API key publicly.

### 5. Run Database Migrations

```bash
alembic upgrade head
```

### 6. Start the Application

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

**POST** `/Document`

Accepts a customer complaint and an optional PDF document.

Request fields:

| Field | Type | Required |
|---|---|---|
| customer_message | String | Yes |
| file | PDF file | No |

Example complaint:

```text
My name is David. I was charged ₦15,000 for waste
collection, but my agreed monthly fee is ₦10,000.
I have my payment receipt and service agreement.
```

Example structured response:

```json
{
  "id": 1,
  "customer_name": "David",
  "issue_type": "Billing Discrepancy",
  "amount_charged": "15000",
  "expected_amount": "10000",
  "disputed_amount": "5000",
  "discrepancy_type": "Overcharge",
  "evidence_mentioned": [
    "payment receipt",
    "service agreement"
  ],
  "document_relevance": "Not assessed",
  "evidence_found": [],
  "evidence_assessment": "Not assessed",
  "risk_level": "Low"
}
```

*The example illustrates the response structure; actual AI-generated descriptions and risk assessments may vary.*

### 2. Retrieve a Dispute

**GET** `/disputes/{dispute_id}`

Retrieves a previously saved dispute analysis using its ID.

Example:

```text
GET /disputes/1
```

## Validation and Processing Limits

- Maximum customer message length: 20,000 characters.
- Maximum PDF upload size: 10 MB.
- Maximum PDF page count: 100 pages.
- Supported document format: PDF.
- Password-protected PDFs are not supported.
- Scanned PDFs requiring OCR are not supported.
- Empty or unreadable PDF documents are rejected.

## AI Output Validation

The Gemini API generates structured dispute assessments based on a defined Pydantic schema.

The application validates the returned data before saving it to the database.

This helps ensure that monetary values, risk classifications, evidence assessments, and other fields follow the expected structure.

## Key Engineering Concepts Demonstrated

- Asynchronous Python programming.
- REST API development with FastAPI.
- LLM API integration.
- Structured generation and schema validation.
- Document processing and text extraction.
- Relational database design.
- ORM-based database operations.
- Database migrations with Alembic.
- Environment variable and API credential management.
- Input validation and exception handling.

## Current Limitations

- PDF text extraction does not include OCR for scanned documents.
- Only PDF documents are supported.
- Risk classifications depend on AI-generated assessments and should be reviewed before operational decisions.
- The application is currently a backend MVP and does not include a frontend interface.

## Future Improvements

- Implement OCR for scanned documents.
- Add automated evaluation of AI output accuracy.
- Introduce authentication and role-based access control.
- Add automated testing.
- Support additional document formats.
- Deploy the application to a production environment.

## Author

**Oluwatimilehin Akinosho**

Computer Science Student | Applied AI Engineering

- GitHub: [akinosho-oluwatimilehin](https://github.com/akinosho-oluwatimilehin)
- LinkedIn: [Oluwatimilehin Akinosho](https://www.linkedin.com/in/akinosho-oluwatimilehin/)
