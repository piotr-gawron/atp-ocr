# atp-python

Python service that parses ATP (Accord Transport Périssables) certificates from PDF files using OCR.

## What it does

Accepts a PDF certificate, runs OCR via `surya`, and extracts structured certificate data (VIN, dates, issuing authority, tests, refrigeration unit, etc.).

## Running

**CLI:**
```bash
python main.py path/to/certificate.pdf
```

**API:**
```bash
python api.py
```
Starts FastAPI server on `http://0.0.0.0:8000`.

## API

See [API.md](API.md).

## Environment

Copy `.env` and set your key:
```
API_KEY=your-secret-key-here
```

## Project structure

```
main.py                         # CLI entrypoint
api.py                          # FastAPI entrypoint
features/
  ocr/
    queries/
      GetPageEntriesForPdfFileQuery.py    # PDF -> page OCR entries
  atp_parser/
    queries/
      GetTuvCertificateFromPageEntriesQuery.py  # page entries -> Certificate
    dtos/                       # Certificate, CertificateTest, PowerEntry, RefrigerationUnit
utils/
  CustomEncoder.py              # JSON encoder for DTOs
tests/
```

## Dependencies

Install:
```bash
pip install -r requirements.txt
```

Key packages: `surya-ocr`, `fastapi`, `uvicorn`, `pydantic`, `python-dotenv`, `PyMuPDF`.
