import json
import os
import tempfile

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from surya.detection import DetectionPredictor
from surya.foundation import FoundationPredictor
from surya.recognition import RecognitionPredictor

from features.atp_parser.queries.GetCertificateFromPageEntriesQuery import GetCertificateFromPageEntriesQuery
from features.ocr.queries.GetPageEntriesForPdfFileQuery import GetPageEntriesForPdfFileQuery
from utils.CustomEncoder import CustomEncoder

load_dotenv()
API_KEY = os.getenv("API_KEY")

foundation_predictor = FoundationPredictor()
det_predictor = DetectionPredictor()
rec_predictor = RecognitionPredictor(foundation_predictor)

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
    verify_token(credentials)

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        page_entries = GetPageEntriesForPdfFileQuery.execute(tmp_path)
        certificate = GetCertificateFromPageEntriesQuery.execute(page_entries)

        if certificate is None:
            raise HTTPException(status_code=400, detail="File does not match any template")

        return json.loads(json.dumps(certificate, cls=CustomEncoder, ensure_ascii=False))
    finally:
        os.unlink(tmp_path)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
