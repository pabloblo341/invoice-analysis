# 🧾 Invoice Extraction Pipeline

An end-to-end AI-powered pipeline that extracts structured data from PDF invoices using a multi-layer extraction strategy and a CrewAI agent powered by GPT-4o-mini. Outputs clean JSON and Excel files ready for accounting workflows.

---

## Features

- **Multi-layer PDF extraction**: PyMuPDF → PDFMiner → Tesseract OCR fallback — handles both text-based and scanned invoices
- **AI extraction agent**: CrewAI agent with structured Pydantic output schema (invoice header + line items)
- **Async batch processing**: Processes multiple invoices in parallel using `asyncio`
- **Structured output**: Exports results to JSON and Excel
- **REST API**: FastAPI endpoint to trigger processing programmatically
- **Dockerized**: Ready for containerized deployment (tested on Azure Container Apps)

---

## Architecture

```
PDF files
   │
   ▼
Extractpdfminer.py        ← Multi-strategy text extraction (PyMuPDF / PDFMiner / OCR)
   │
   ▼
crew_execution.py         ← Async CrewAI batch orchestration
   │
   ▼
agentTask.py              ← GPT-4o-mini agent + Pydantic schema validation
   │
   ▼
File_managment.py         ← JSON + Excel export
   │
   ▼
FastAPI.py                ← REST API layer
```

---

## Output Schema

Each invoice is extracted into a structured JSON object:

```json
{
  "invoiceNumber": "INV-2024-001",
  "invoiceDate": "2024-06-01",
  "vendorName": "Vendor Name",
  "currency": "EUR",
  "totalAmountBeforeTax": 542.22,
  "taxAmount": 1.16,
  "totalAmountAfterTax": 543.38,
  "lineItems": [
    {
      "itemName": "Flight Ticket",
      "unitPriceBeforeTax": 536.72,
      "lineTotalAfterTax": 536.72,
      "servicePeriodStart": "2024-06-08",
      "servicePeriodEnd": "2024-06-08",
      "keywords": ["flight", "travel"]
    }
  ]
}
```

---

## Stack

| Layer | Technology |
|---|---|
| PDF extraction | PyMuPDF, PDFMiner, Tesseract OCR |
| AI agent | CrewAI, GPT-4o-mini |
| Validation | Pydantic v2 |
| API | FastAPI |
| Async | asyncio |
| Output | JSON, openpyxl (Excel) |
| Deployment | Docker, Azure Container Apps |

---

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/invoice-extraction-pipeline.git
cd invoice-extraction-pipeline
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

Create a `.env` file:

```env
OPENAI_API_KEY=your_openai_api_key
POPPLER_PATH=/usr/bin
TESSERACT_PATH=/usr/bin/tesseract
```

### 4. Run via Python

```python
from invoice import process_invoices

result = process_invoices(
    folder_path="./invoices/",
    output_path="./output/results"
)
print(result)
```

### 5. Run via API

```bash
uvicorn FastAPI:app --reload
```

```bash
curl -X POST "http://localhost:8000/process/" \
  -H "Content-Type: application/json" \
  -d '{"folder_path": "./invoices/", "output_path": "./output/results"}'
```

---

## Project Structure

```
├── agentTask.py          # CrewAI agent definition + Pydantic schema
├── config.py             # Environment configuration
├── crew_execution.py     # Async batch execution
├── Extractpdfminer.py    # Multi-strategy PDF text extraction
├── FastAPI.py            # REST API
├── File_managment.py     # JSON + Excel export
├── invoice.py            # Main pipeline orchestration
├── requirements.txt
└── .env.example
```

---

## Notes

- Scanned PDFs are automatically detected and processed via OCR (Tesseract)
- The agent retries up to 3 times on invalid JSON output
- Async execution significantly reduces processing time on large batches
