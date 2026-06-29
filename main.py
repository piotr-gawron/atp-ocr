import json
import logging
import os
import sys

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

if __name__ == "__main__":
    app_logger.info("main.py started")
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
    else:
        print("Usage: python main.py path/to/file.pdf")
        sys.exit(1)

    print(f"Path: {pdf_path}")
    page_entries = GetPageEntriesForPdfFileQuery.execute(pdf_path)
    print(json.dumps([p.to_dict() for p in page_entries], cls=CustomEncoder, ensure_ascii=False, indent=2))
