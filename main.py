import json
import sys

from surya.recognition import RecognitionPredictor
from surya.detection import DetectionPredictor
from surya.foundation import FoundationPredictor

from features.atp_parser.queries.GetTuvCertificateFromPageEntriesQuery import GetCertificateFromPageEntriesQuery
from features.ocr.queries.GetPageEntriesForPdfFileQuery import GetPageEntriesForPdfFileQuery
from utils.CustomEncoder import CustomEncoder

# Load models once at startup
foundation_predictor = FoundationPredictor()
det_predictor = DetectionPredictor()
rec_predictor = RecognitionPredictor(foundation_predictor)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
    else:
        pdf_path = "/home/gawi/Downloads/atp/tuv/0TV050212-37300817.pdf"

    print(f"Path: {pdf_path}')")
    page_entries = GetPageEntriesForPdfFileQuery.execute(pdf_path)
    certificate = GetCertificateFromPageEntriesQuery.execute(page_entries)
    # print(json.dumps(page_entries, cls=CustomEncoder, ensure_ascii=False, indent=2))
    print(json.dumps(certificate, cls=CustomEncoder, ensure_ascii=False, indent=2))
