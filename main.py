import json
import logging
import os
import sys

from features.ocr.queries.GetPageEntriesForPdfFileViaDatalabQuery import (
    GetPageEntriesForPdfFileViaDatalabQuery,
    _parse_word_bbox_html,
)
from utils.CustomEncoder import CustomEncoder

os.makedirs("logs", exist_ok=True)
_formatter = logging.Formatter("%(asctime)s %(levelname)s - %(message)s")
app_logger = logging.getLogger("app")
app_logger.setLevel(logging.INFO)
app_logger.addHandler(logging.FileHandler("logs/app.log"))
app_logger.addHandler(logging.StreamHandler())
for _h in app_logger.handlers:
    _h.setFormatter(_formatter)

PDF_FILES = [
    "/home/gawi/Downloads/atp/tuv/9TV058597-37300294.pdf",
    "/home/gawi/Downloads/atp/tuv/XTV060648-37300322.pdf",
]

if __name__ == "__main__":
    app_logger.info("main.py started")

    output_dir = "/home/gawi/PycharmProjects/atp-python/tests/features/ocr/queries/fixtures"
    os.makedirs(output_dir, exist_ok=True)

    pdf_paths = sys.argv[1:] if len(sys.argv) > 1 else PDF_FILES

    for pdf_path in pdf_paths:
        stem = os.path.splitext(os.path.basename(pdf_path))[0]
        app_logger.info(f"Processing: {pdf_path}")

        result = GetPageEntriesForPdfFileViaDatalabQuery._convert(
            pdf_path,
            url=os.environ.get("DATALAB_API_URL", "https://www.datalab.to/api/v1/convert"),
            mode=os.environ.get("DATALAB_MODE", "accurate"),
            headers={"X-API-Key": os.environ.get("DATALAB_API_KEY", "")},
            timeout_s=float(os.environ.get("DATALAB_TIMEOUT", "300")),
        )

        raw_html_path = os.path.join(output_dir, f"{stem}.html")
        with open(raw_html_path, "w", encoding="utf-8") as f:
            f.write(result.get("html", ""))
        app_logger.info(f"Raw HTML saved: {raw_html_path}")

        page_entries = _parse_word_bbox_html(result.get("html", ""))

        json_path = os.path.join(output_dir, f"{stem}.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump([p.to_dict() for p in page_entries], f, cls=CustomEncoder, ensure_ascii=False, indent=2)
        app_logger.info(f"Page entries saved: {json_path}")
