import json
import logging
import os
import tempfile

import pypdfium2 as pdfium
from dotenv import load_dotenv

load_dotenv()

import uvicorn
from fastapi import FastAPI, UploadFile, File, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from features.atp_parser.queries.GetCertificateFromPageEntriesQuery import GetCertificateFromPageEntriesQuery
from features.ocr.queries.GetPageEntriesForPdfFileQuery import GetPageEntriesForPdfFileQuery
from utils.CustomEncoder import CustomEncoder

API_KEY = os.getenv("API_KEY")

os.makedirs("logs", exist_ok=True)
app_logger = logging.getLogger("app")
app_logger.setLevel(logging.INFO)
_formatter = logging.Formatter("%(asctime)s %(levelname)s - %(message)s")
_file_handler = logging.FileHandler("logs/app.log")
_file_handler.setFormatter(_formatter)
_stream_handler = logging.StreamHandler()
_stream_handler.setFormatter(_formatter)
app_logger.addHandler(_file_handler)
app_logger.addHandler(_stream_handler)

app = FastAPI()
bearer = HTTPBearer()


def verify_token(credentials: HTTPAuthorizationCredentials = Security(bearer)):
    if credentials.credentials != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


@app.post("/ocr/api/certificate")
async def parse_certificate(
        file: UploadFile = File(...),
        credentials: HTTPAuthorizationCredentials = Security(bearer),
):
    app_logger.info("POST /ocr/api/certificate - request received")
    verify_token(credentials)

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        app_logger.info(f"Parsing started for {tmp_path}")
        pdf = pdfium.PdfDocument(tmp_path)
        try:
            page_count = len(pdf)
        finally:
            pdf.close()
        if page_count > 3:
            app_logger.warning("POST /ocr/api/certificate - File contains too many pages")
            raise HTTPException(status_code=400, detail="File contains too many pages: " + str(page_count))

        app_logger.info(f"OCR started for {tmp_path}")
        page_entries = GetPageEntriesForPdfFileQuery.execute(tmp_path)
        app_logger.info(f"OCR complete: {len(page_entries)} page(s)")

        certificate = GetCertificateFromPageEntriesQuery.execute(page_entries)
        app_logger.info(f"Parsing complete: certificate={'found' if certificate else 'not found'}")

        if certificate is None:
            app_logger.warning("POST /ocr/api/certificate - file does not match any template")
            raise HTTPException(status_code=400, detail="File does not match any template")

        return json.loads(json.dumps(certificate, cls=CustomEncoder, ensure_ascii=False))
    except HTTPException:
        raise
    except Exception as e:
        app_logger.error(f"POST /ocr/api/certificate - processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        os.unlink(tmp_path)


LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "access": {
            "()": "uvicorn.logging.AccessFormatter",
            "fmt": '%(asctime)s %(client_addr)s - "%(request_line)s" %(status_code)s',
            "use_colors": False,
        },
    },
    "handlers": {
        "access_file": {
            "class": "logging.FileHandler",
            "filename": "logs/access.log",
            "formatter": "access",
        },
    },
    "loggers": {
        "uvicorn.access": {
            "handlers": ["access_file"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, log_config=LOGGING_CONFIG)
