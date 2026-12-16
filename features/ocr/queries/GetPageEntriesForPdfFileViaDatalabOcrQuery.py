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
  DATALAB_PROCESSING_LOCATION  optional  - eu | us (default eu). Datalab runs
                    /ocr only in the US, so with eu this query fails before
                    uploading anything.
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
from features.ocr.queries.GetPageEntriesForPdfFileViaDatalabQuery import (
    _delete_file,
    _delete_result,
    _download_result,
    _upload_file,
)

load_dotenv()

logger = logging.getLogger("app")

_DEFAULT_OCR_URL = "https://www.datalab.to/api/v1/ocr"

# surya sometimes stacks several visual rows into one text line, marking the
# breaks with <br> (any variant). Such a line's bbox spans all the rows.
_BR_RE = re.compile(r"<br\s*/?>", re.IGNORECASE)


def _split_br_rows(text: str, bbox: list) -> list:
    """Split a <br>-joined text line into per-row (text, bbox) pairs.

    The block's height is divided equally among the rows (top to bottom); each
    row keeps the full x-range. Returns [(text, bbox)] unchanged when there is
    no <br>. Empty segments are dropped.
    """
    parts = [p.strip() for p in _BR_RE.split(text)]
    parts = [p for p in parts if p]
    if len(parts) <= 1:
        return [(parts[0], bbox)] if parts else []
    x1, y1, x2, y2 = bbox
    height = (y2 - y1) / len(parts)
    rows = []
    for i, part in enumerate(parts):
        top = y1 + i * height
        bottom = y1 + (i + 1) * height
        rows.append((part, [x1, top, x2, bottom]))
    return rows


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
                float_bbox = [float(v) for v in line["bbox"]]
                confidence = float(line.get("confidence", 1.0))
                angle = _polygon_angle(line.get("polygon"))
                for row_text, row_bbox in _split_br_rows(text, float_bbox):
                    entries.append(
                        TextEntry(
                            text=row_text,
                            confidence=confidence,
                            bbox=[int(round(v)) for v in row_bbox],
                            angle=angle,
                        )
                    )
            pages_layout.append(PageEntry(page_number=page_num, page_entries=entries))
        return pages_layout

    @staticmethod
    def _ocr(pdf_path, url, headers, timeout_s) -> dict:
        """Upload the PDF, run /ocr on it, poll until complete, return result.

        `processing_location` rejects multipart uploads, so the file goes up via
        the direct-upload flow and /ocr gets its `datalab://` reference as
        `file_url` (not in Datalab's /ocr spec, but its error message points
        there). The uploaded file is deleted afterwards, whatever the outcome.
        """
        location = os.environ.get("DATALAB_PROCESSING_LOCATION", "eu")
        if location == "eu":
            # Fail before uploading: the file must not leave the EU for nothing.
            raise RuntimeError(
                "Datalab legacy /ocr runs only in the US and is not available with "
                "DATALAB_PROCESSING_LOCATION=eu; use GetPageEntriesForPdfFileViaDatalabQuery (/convert)."
            )
        uploaded = _upload_file(pdf_path, url, headers, location)
        try:
            return GetPageEntriesForPdfFileViaDatalabOcrQuery._submit_and_poll(
                uploaded["reference"], location, url, headers, timeout_s
            )
        finally:
            _delete_file(url, uploaded["file_id"], headers)

    @staticmethod
    def _submit_and_poll(reference, location, url, headers, timeout_s) -> dict:
        submit = requests.post(
            url,
            headers=headers,
            data={
                "file_url": reference,
                "processing_location": location,
                "skip_cache": "true",
            },
        )
        if not submit.ok:
            # Keep Datalab's error body: it says why, e.g. a rejected region.
            raise RuntimeError(f"Datalab OCR submit failed ({submit.status_code}): {submit.text}")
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
                # Download before deleting: the delete removes what result_url points to.
                try:
                    result = _download_result(result)
                finally:
                    _delete_result(url, submitted.get("request_id"), headers)
                if result.get("success") is False:
                    raise RuntimeError(f"Datalab OCR failed: {result.get('error')}")
                return result
            if status == "failed":
                _delete_result(url, submitted.get("request_id"), headers)
                raise RuntimeError(f"Datalab OCR failed: {result.get('error')}")
            if time.monotonic() > deadline:
                raise TimeoutError(f"Datalab OCR timed out after {timeout_s}s")
            time.sleep(2)
