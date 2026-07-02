import logging
import os
import tempfile

import pypdfium2 as pdfium
from dotenv import load_dotenv

load_dotenv()

import uvicorn
from fastapi import FastAPI, UploadFile, File, HTTPException, Security
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from features.ocr.queries.GetPageEntriesForPdfFileViaDatalabQuery import GetPageEntriesForPdfFileViaDatalabQuery
from features.ocr.queries.GetPageEntriesForPdfFileViaDatalabOcrQuery import GetPageEntriesForPdfFileViaDatalabOcrQuery

API_KEY = os.getenv("API_KEY")
MAX_PAGES = int(os.getenv("MAX_PAGES", "3"))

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


@app.post("/ocr/pages")
async def ocr_pages(
        file: UploadFile = File(...),
        credentials: HTTPAuthorizationCredentials = Security(bearer),
):
    app_logger.info("POST /ocr/pages - request received")
    verify_token(credentials)

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        pdf = pdfium.PdfDocument(tmp_path)
        try:
            page_count = len(pdf)
        finally:
            pdf.close()
        if page_count > MAX_PAGES:
            app_logger.warning(f"POST /ocr/pages - file has {page_count} pages, limit is {MAX_PAGES}")
            raise HTTPException(status_code=400, detail=f"File contains too many pages: {page_count}")

        app_logger.info(f"OCR started for {tmp_path}")
        page_entries = GetPageEntriesForPdfFileViaDatalabQuery.execute(tmp_path)
        app_logger.info(f"OCR complete: {len(page_entries)} page(s)")

        return [p.to_dict() for p in page_entries]
    except HTTPException:
        raise
    except Exception as e:
        app_logger.error(f"POST /ocr/pages - processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        os.unlink(tmp_path)


@app.post("/ocr_old/pages")
async def ocr_old_pages(
        file: UploadFile = File(...),
        credentials: HTTPAuthorizationCredentials = Security(bearer),
):
    app_logger.info("POST /ocr_old/pages - request received")
    verify_token(credentials)

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        pdf = pdfium.PdfDocument(tmp_path)
        try:
            page_count = len(pdf)
        finally:
            pdf.close()
        if page_count > MAX_PAGES:
            app_logger.warning(f"POST /ocr_old/pages - file has {page_count} pages, limit is {MAX_PAGES}")
            raise HTTPException(status_code=400, detail=f"File contains too many pages: {page_count}")

        app_logger.info(f"OCR (deprecated /ocr) started for {tmp_path}")
        page_entries = GetPageEntriesForPdfFileViaDatalabOcrQuery.execute(tmp_path)
        app_logger.info(f"OCR (deprecated /ocr) complete: {len(page_entries)} page(s)")

        return [p.to_dict() for p in page_entries]
    except HTTPException:
        raise
    except Exception as e:
        app_logger.error(f"POST /ocr_old/pages - processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        os.unlink(tmp_path)


@app.post("/ocr/html", response_class=HTMLResponse)
async def ocr_html(
        file: UploadFile = File(...),
        credentials: HTTPAuthorizationCredentials = Security(bearer),
):
    app_logger.info("POST /ocr/html - request received")
    verify_token(credentials)

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        pdf = pdfium.PdfDocument(tmp_path)
        try:
            page_count = len(pdf)
        finally:
            pdf.close()
        if page_count > MAX_PAGES:
            app_logger.warning(f"POST /ocr/html - file has {page_count} pages, limit is {MAX_PAGES}")
            raise HTTPException(status_code=400, detail=f"File contains too many pages: {page_count}")

        app_logger.info(f"HTML conversion started for {tmp_path}")
        html = GetPageEntriesForPdfFileViaDatalabQuery.get_html(tmp_path)
        app_logger.info("HTML conversion complete")

        return HTMLResponse(content=html)
    except HTTPException:
        raise
    except Exception as e:
        app_logger.error(f"POST /ocr/html - processing failed: {e}")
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
