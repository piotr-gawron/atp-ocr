"""OCR via Datalab's (deprecated) `/ocr` API with native line-level entries.

Drop-in alternative to GetPageEntriesForPdfFileViaDatalabQuery: same
`execute(pdf_path) -> list[PageEntry]` contract, but instead of getting
word-level bboxes from `/convert` and rebuilding lines with gap/row heuristics,
it uses the deprecated `/ocr` endpoint, which returns surya's own line
segmentation directly.

Each element of a page's `text_lines` maps 1:1 onto a TextEntry:
  text        -> text
  confidence  -> confidence
  bbox        -> bbox        (floats [x1, y1, x2, y2], rounded to int here to
                              match the convert path and downstream matching)
  polygon     -> angle       (baseline angle from the polygon's top edge)

Trade-off vs the convert path: no reconstruction layer (no HTML parse, no
column/row clustering), so accuracy doesn't leak through those heuristics — but
also no wide-gap cell splitting, so two columns Datalab keeps on one visual line
will land in a single entry. Validate against real certificates.

Note: the `/ocr` endpoint is deprecated by Datalab and may be removed.

Config (environment / .env):
  DATALAB_API_KEY   required  - your Datalab API key (X-API-Key header)
  DATALAB_OCR_API_URL  optional  - ocr endpoint (default www.datalab.to/...)
  DATALAB_TIMEOUT   optional  - max seconds to wait for completion (default 300)
  DATALAB_RESIDENCY_REGION  optional  - data residency region (default eu)
"""
import logging
import math
import os
import re
import time

import requests
from dotenv import load_dotenv

from features.ocr.dtos.PageEntry import PageEntry
from features.ocr.dtos.TextEntry import TextEntry

load_dotenv()

logger = logging.getLogger("app")

_DEFAULT_OCR_URL = "https://www.datalab.to/api/v1/ocr"


def _polygon_angle(polygon: list) -> float:
    """Baseline angle (deg) from the polygon's top edge (top-left -> top-right).

    surya polygons are 4 points in order: top-left, top-right, bottom-right,
    bottom-left. Falls back to 0.0 for malformed polygons.
    """
    if not polygon or len(polygon) < 2:
        return 0.0
    (x1, y1), (x2, y2) = polygon[0], polygon[1]
    return math.degrees(math.atan2(y2 - y1, x2 - x1))


class GetPageEntriesForPdfFileViaDatalabOcrQuery:
    @staticmethod
    def execute(pdf_path: str) -> list[PageEntry]:
        api_key = os.environ.get("DATALAB_API_KEY")
        if not api_key:
            raise RuntimeError("DATALAB_API_KEY is not set (env or .env).")

        url = os.environ.get("DATALAB_OCR_API_URL", _DEFAULT_OCR_URL)
        timeout_s = float(os.environ.get("DATALAB_TIMEOUT", "300"))
        headers = {"X-API-Key": api_key}

        result = GetPageEntriesForPdfFileViaDatalabOcrQuery._ocr(
            pdf_path, url, headers, timeout_s
        )

        pages = result.get("pages")
        if pages is None:
            raise RuntimeError("Datalab OCR response missing 'pages' output.")

        pages_layout = GetPageEntriesForPdfFileViaDatalabOcrQuery._to_page_entries(pages)
        logger.info(f"Datalab OCR (deprecated /ocr) complete: {len(pages_layout)} page(s)")
        return pages_layout

    @staticmethod
    def _to_page_entries(pages: list) -> list[PageEntry]:
        pages_layout: list[PageEntry] = []
        for page_num, page in enumerate(pages):
            entries = []
            for line in page.get("text_lines", []):
                text = (line.get("text") or "").strip()
                if not text:
                    continue
                bbox = [int(round(float(v))) for v in line["bbox"]]
                entries.append(
                    TextEntry(
                        text=text,
                        confidence=float(line.get("confidence", 1.0)),
                        bbox=bbox,
                        angle=_polygon_angle(line.get("polygon")),
                    )
                )
            pages_layout.append(PageEntry(page_number=page_num, page_entries=entries))
        return pages_layout

    @staticmethod
    def _ocr(pdf_path, url, headers, timeout_s) -> dict:
        """Submit the PDF to the /ocr endpoint, poll until complete, return result."""
        with open(pdf_path, "rb") as f:
            submit = requests.post(
                url,
                headers=headers,
                files={"file": (os.path.basename(pdf_path), f, "application/pdf")},
                data={
                    "residency_region": os.environ.get("DATALAB_RESIDENCY_REGION", "eu"),
                },
            )
        submit.raise_for_status()
        submitted = submit.json()
        if not submitted.get("success"):
            raise RuntimeError(f"Datalab OCR submit failed: {submitted.get('error')}")

        check_url = submitted["request_check_url"]
        logger.info(f"Datalab OCR request submitted: {submitted.get('request_id')}")

        deadline = time.monotonic() + timeout_s
        while True:
            poll = requests.get(check_url, headers=headers)
            poll.raise_for_status()
            result = poll.json()
            status = result.get("status")
            if status == "complete":
                if result.get("success") is False:
                    raise RuntimeError(f"Datalab OCR failed: {result.get('error')}")
                return result
            if status == "failed":
                raise RuntimeError(f"Datalab OCR failed: {result.get('error')}")
            if time.monotonic() > deadline:
                raise TimeoutError(f"Datalab OCR timed out after {timeout_s}s")
            time.sleep(2)
