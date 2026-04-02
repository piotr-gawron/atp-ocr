import asyncio
import json
import multiprocessing
import os
import tempfile

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from features.atp_parser.queries.GetCertificateFromPageEntriesQuery import GetCertificateFromPageEntriesQuery
from features.ocr.queries.GetPageEntriesForPdfFileQuery import GetPageEntriesForPdfFileQuery
from utils.CustomEncoder import CustomEncoder

load_dotenv()
API_KEY = os.getenv("API_KEY")

PROCESSING_TIMEOUT = 600  # 10 minutes

app = FastAPI()
bearer = HTTPBearer()


def _process_pdf(tmp_path, result_queue, error_queue):
    try:
        page_entries = GetPageEntriesForPdfFileQuery.execute(tmp_path)
        certificate = GetCertificateFromPageEntriesQuery.execute(page_entries)
        result_queue.put(certificate)
    except Exception as e:
        error_queue.put(str(e))


def verify_token(credentials: HTTPAuthorizationCredentials = Security(bearer)):
    if credentials.credentials != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


@app.post("/ocr/api/certificate")
async def parse_certificate(
        file: UploadFile = File(...),
        credentials: HTTPAuthorizationCredentials = Security(bearer),
):
    verify_token(credentials)

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        result_queue = multiprocessing.Queue()
        error_queue = multiprocessing.Queue()
        proc = multiprocessing.Process(target=_process_pdf, args=(tmp_path, result_queue, error_queue))
        proc.start()

        def wait():
            proc.join(timeout=PROCESSING_TIMEOUT)
            if proc.is_alive():
                proc.terminate()
                proc.join()
                return "timeout", None
            if not error_queue.empty():
                return "error", error_queue.get()
            return "ok", result_queue.get()

        status, result = await asyncio.to_thread(wait)

        if status == "timeout":
            raise HTTPException(status_code=504, detail="Processing timed out")
        if status == "error":
            raise HTTPException(status_code=500, detail=result)

        certificate = result
        if certificate is None:
            raise HTTPException(status_code=400, detail="File does not match any template")

        return json.loads(json.dumps(certificate, cls=CustomEncoder, ensure_ascii=False))
    finally:
        os.unlink(tmp_path)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
