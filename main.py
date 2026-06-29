import json
import logging
import os
import sys

from surya.detection import DetectionPredictor
from surya.foundation import FoundationPredictor
from surya.recognition import RecognitionPredictor

from features.atp_parser.queries.GetCertificateFromPageEntriesQuery import GetCertificateFromPageEntriesQuery
from features.ocr.queries.GetPageEntriesForPdfFileQuery import GetPageEntriesForPdfFileQuery
from utils.CustomEncoder import CustomEncoder

os.makedirs("logs", exist_ok=True)
_formatter = logging.Formatter("%(asctime)s %(levelname)s - %(message)s")
app_logger = logging.getLogger("app")
app_logger.setLevel(logging.INFO)
app_logger.addHandler(logging.FileHandler("logs/app.log"))
app_logger.addHandler(logging.StreamHandler())
for _h in app_logger.handlers:
    _h.setFormatter(_formatter)

# Load models once at startup
foundation_predictor = FoundationPredictor()
det_predictor = DetectionPredictor()
rec_predictor = RecognitionPredictor(foundation_predictor)

if __name__ == "__main__":
    app_logger.info("main.py started")
    from surya.settings import settings

    print(settings.RECOGNITION_BATCH_SIZE)
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
    else:
        pdf_path = "/home/gawi/Downloads/atp/tuv/6TV074515-37490450.pdf"

    print(f"Path: {pdf_path}')")
    page_entries = GetPageEntriesForPdfFileQuery.execute(pdf_path)
    print(json.dumps(page_entries, cls=CustomEncoder, ensure_ascii=False, indent=2))
    certificate = GetCertificateFromPageEntriesQuery.execute(page_entries)
    print(json.dumps(certificate, cls=CustomEncoder, ensure_ascii=False, indent=2))
