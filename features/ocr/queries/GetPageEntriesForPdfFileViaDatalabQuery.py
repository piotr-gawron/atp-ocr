"""OCR via the hosted Datalab `/convert` API with per-word bounding boxes.

Drop-in alternative to GetPageEntriesForPdfFileQuery: same
`execute(pdf_path) -> list[PageEntry]` contract, but instead of running surya
locally it submits the PDF to Datalab's cloud and reconstructs line-level
entries from the HTML output.

Why HTML + word_bboxes (not json): the hosted json output only exposes
layout-level blocks (Text, Table, ...), not lines. With `word_bboxes=true` the
HTML inlines every word as `<span data-bbox="x1 y1 x2 y2" data-confidence="..">`.
Datalab also marks visual line breaks with `<br/>` and separates structural
regions (paragraphs, table cells) with block tags, and pages with
`<div class="page" data-page-id="N">`. We rebuild line-level TextEntry objects
by grouping words between those boundaries — using Datalab's own segmentation
rather than geometric clustering (so columns/cells don't merge).

Config (environment / .env):
  DATALAB_API_KEY   required  - your Datalab API key (X-API-Key header)
  DATALAB_API_URL   optional  - convert endpoint (default www.datalab.to/...)
  DATALAB_MODE      optional  - fast | balanced | accurate (default accurate)
  DATALAB_TIMEOUT   optional  - max seconds to wait for completion (default 300)
  DATALAB_PROCESSING_LOCATION  optional  - eu | us, where the file is stored and
                    processed (default eu). Sent with Datalab's direct-upload
                    flow, since processing_location rejects multipart uploads.
"""
import logging
import math
import os
import time
from html.parser import HTMLParser

import requests
from dotenv import load_dotenv

from features.ocr.dtos.PageEntry import PageEntry
from features.ocr.dtos.TextEntry import TextEntry

load_dotenv()

logger = logging.getLogger("app")

_DEFAULT_URL = "https://www.datalab.to/api/v1/convert"

# A row can hold several logical cells separated by a wide "tab" gap that
# Datalab keeps on one line (no <br/>). Split a reconstructed line wherever the
# horizontal gap between consecutive words exceeds this multiple of the line's
# median word height. Intra-phrase gaps are ~<1x height; tab gaps are several x.
_GAP_FACTOR = float(os.environ.get("DATALAB_LINE_GAP_FACTOR", "1"))

# Datalab sometimes stacks two visual rows in one block with no <br/> (e.g.
# bilingual German/English labels). Such a merged line, sorted by x, would
# interleave the rows. So we first separate words whose vertical centers differ
# by more than this multiple of the median word height into distinct rows.
_ROW_FACTOR = float(os.environ.get("DATALAB_ROW_GAP_FACTOR", "0.5"))

# Tags that end the current visual line when opened or closed.
_BLOCK_TAGS = {
    "p", "div", "td", "th", "tr", "li", "ol", "ul", "table",
    "h1", "h2", "h3", "h4", "h5", "h6", "caption", "section", "header", "footer",
}


def _delete_result(api_url: str, request_id: str | None, headers: dict) -> None:
    """Delete a finished request's stored result from Datalab (best effort).

    Datalab otherwise keeps results for about a day. A failed delete only logs
    a warning: the result is already in hand, so OCR should not fail over it.
    """
    if not request_id:
        return
    delete_url = f"{api_url.rsplit('/', 1)[0]}/results/{request_id}"
    try:
        requests.delete(delete_url, headers=headers).raise_for_status()
    except requests.RequestException as e:
        logger.warning(f"Datalab result delete failed for {request_id}: {e}")


def _upload_file(pdf_path: str, api_url: str, headers: dict, location: str) -> dict:
    """Upload the PDF to Datalab storage in `location` (direct-upload flow).

    `processing_location` rejects multipart uploads, so the file goes up via a
    presigned URL first and convert then references it as `datalab://file-N`.
    Returns the upload response (`file_id`, `reference`).
    """
    base = api_url.rsplit("/", 1)[0]
    upload = requests.post(
        f"{base}/files/upload",
        headers=headers,
        json={
            "filename": os.path.basename(pdf_path),
            "content_type": "application/pdf",
            "processing_location": location,
        },
    )
    upload.raise_for_status()
    uploaded = upload.json()

    with open(pdf_path, "rb") as f:
        put = requests.put(
            uploaded["upload_url"], data=f, headers={"Content-Type": "application/pdf"}
        )
    put.raise_for_status()

    confirm = requests.get(f"{base}/files/{uploaded['file_id']}/confirm", headers=headers)
    confirm.raise_for_status()
    if not confirm.json().get("success"):
        raise RuntimeError(f"Datalab upload confirm failed: {confirm.json().get('message')}")
    return uploaded


def _delete_file(api_url: str, file_id: int, headers: dict) -> None:
    """Delete an uploaded source file from Datalab storage (best effort)."""
    delete_url = f"{api_url.rsplit('/', 1)[0]}/files/{file_id}"
    try:
        requests.delete(delete_url, headers=headers).raise_for_status()
    except requests.RequestException as e:
        logger.warning(f"Datalab file delete failed for {file_id}: {e}")


def _download_result(result: dict) -> dict:
    """Fetch the content of a result that comes back as a signed `result_url`.

    EU requests return the document via `result_url` instead of inline. The
    URL authorizes itself, so no API key is sent. Non-null polling fields are
    kept on top of the download, as Datalab's docs recommend.
    """
    if not result.get("result_url"):
        logger.info("Datalab result returned inline (no result_url)")
        return result
    logger.info("Datalab result downloaded from signed result_url")
    download = requests.get(result["result_url"], timeout=60)
    download.raise_for_status()
    return {**download.json(), **{k: v for k, v in result.items() if v is not None}}


def _bbox_union(boxes: list) -> list:
    return [
        min(b[0] for b in boxes), min(b[1] for b in boxes),
        max(b[2] for b in boxes), max(b[3] for b in boxes),
    ]


def _cluster_rows(words: list) -> list:
    """Group words of one structural line into visual rows by vertical position.

    Handles stacked rows that share a block with no <br/> between them: words
    are split into a new row wherever the next word's vertical center is more
    than _ROW_FACTOR x the median word height below the previous one.
    """
    if len(words) < 2:
        return [words]
    ordered = sorted(words, key=lambda w: (w["bbox"][1] + w["bbox"][3]) / 2)
    heights = sorted(w["bbox"][3] - w["bbox"][1] for w in ordered)
    med_h = heights[len(heights) // 2] or 1
    tol = _ROW_FACTOR * med_h
    rows = [[ordered[0]]]
    prev_center = (ordered[0]["bbox"][1] + ordered[0]["bbox"][3]) / 2
    for word in ordered[1:]:
        center = (word["bbox"][1] + word["bbox"][3]) / 2
        if center - prev_center > tol:
            rows.append([word])
        else:
            rows[-1].append(word)
        prev_center = center
    return rows


def _sort_words_left_to_right(words: list) -> list:
    """Sort words by x1, but re-insert by x2 when a word contains its x1-successor
    (x1 < next.x1 and x2 > next.x2) — handles corrupt wide bboxes (e.g. TÜV with bad x1)."""
    # Secondary key x2 makes the tie-break deterministic: when two words share
    # x1, the narrower one comes first, so a wide box is never stuck ahead of a
    # word it contains (which would defeat the containment check below).
    ordered = sorted(words, key=lambda w: (w["bbox"][0], w["bbox"][2]))
    i = 0
    while i < len(ordered) - 1:
        x1, _, x2, _ = ordered[i]["bbox"]
        nx1, _, nx2, _ = ordered[i + 1]["bbox"]
        if x1 < nx1 and x2 > nx2:
            word = ordered.pop(i)
            insert_at = next(
                (j for j in range(i, len(ordered)) if x2 <= ordered[j]["bbox"][2]),
                len(ordered),
            )
            ordered.insert(insert_at, word)
        else:
            i += 1
    return ordered


def _split_line_by_gaps(words: list) -> list:
    """Split words (one structural line) into cells on wide horizontal gaps."""
    if len(words) < 2:
        return [words]
    ordered = _sort_words_left_to_right(words)
    heights = sorted(w["bbox"][3] - w["bbox"][1] for w in ordered)
    med_h = heights[len(heights) // 2] or 1
    threshold = _GAP_FACTOR * med_h
    groups = [[ordered[0]]]
    for prev, word in zip(ordered, ordered[1:]):
        if word["bbox"][0] - prev["bbox"][2] > threshold:
            groups.append([word])
        else:
            groups[-1].append(word)
    return groups


def _line_angle(words: list) -> float:
    """Baseline angle (deg) from leftmost to rightmost word center."""
    if len(words) < 2:
        return 0.0
    ordered = sorted(words, key=lambda w: (w["bbox"][0] + w["bbox"][2]) / 2)
    (x1a, y1a, x2a, y2a) = ordered[0]["bbox"]
    (x1b, y1b, x2b, y2b) = ordered[-1]["bbox"]
    fcx, fcy = (x1a + x2a) / 2, (y1a + y2a) / 2
    lcx, lcy = (x1b + x2b) / 2, (y1b + y2b) / 2
    return math.degrees(math.atan2(lcy - fcy, lcx - fcx))


class _WordBoxParser(HTMLParser):
    """Reconstructs pages -> lines -> words from word_bboxes HTML output."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pages: list[list[list[dict]]] = []  # page -> lines -> words
        self._page_lines: list[list[dict]] | None = None
        self._line: list[dict] = []
        self._word: dict | None = None

    # --- line/page boundary helpers ---
    def _flush_line(self):
        if self._line:
            if self._page_lines is None:
                self._page_lines = []
            self._page_lines.append(self._line)
            self._line = []

    def _start_page(self):
        self._flush_line()
        if self._page_lines is not None:
            self.pages.append(self._page_lines)
        self._page_lines = []

    # --- HTMLParser hooks ---
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "div" and "page" in (attrs.get("class") or ""):
            self._start_page()
        elif tag == "br":
            self._flush_line()
        elif tag in _BLOCK_TAGS:
            self._flush_line()
        elif tag == "span" and "data-bbox" in attrs:
            try:
                bbox = [int(round(float(v))) for v in attrs["data-bbox"].split()]
            except (ValueError, KeyError):
                return
            conf = attrs.get("data-confidence")
            self._word = {
                "bbox": bbox,
                "conf": float(conf) if conf is not None else 1.0,
                "text": [],
            }

    def handle_startendtag(self, tag, attrs):
        # <br/> arrives here (self-closing)
        if tag == "br":
            self._flush_line()
        else:
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag == "span" and self._word is not None:
            text = "".join(self._word["text"]).replace("\xa0", " ").strip()
            if text:
                self._line.append(
                    {"text": text, "bbox": self._word["bbox"], "conf": self._word["conf"]}
                )
            self._word = None
        elif tag in _BLOCK_TAGS:
            self._flush_line()

    def handle_data(self, data):
        if self._word is not None:
            self._word["text"].append(data)

    def finish(self):
        self._flush_line()
        if self._page_lines is not None:
            self.pages.append(self._page_lines)


def _parse_word_bbox_html(html: str) -> list[PageEntry]:
    parser = _WordBoxParser()
    parser.feed(html or "")
    parser.finish()

    pages_layout: list[PageEntry] = []
    for page_num, lines in enumerate(parser.pages):
        entries = []
        for words in lines:
            # Split columns by x-gaps first, then rows by y within each column.
            # Doing columns first isolates side-by-side blocks (e.g. footer
            # stamps) so a wrapped second line in one column can't be bridged by
            # the other column's words at an intermediate y.
            for column in _split_line_by_gaps(words):
                for row in _cluster_rows(column):
                    ordered = _sort_words_left_to_right(row)
                    boxes = [w["bbox"] for w in ordered]
                    confs = [w["conf"] for w in ordered]
                    entries.append(
                        TextEntry(
                            text=" ".join(w["text"] for w in ordered),
                            confidence=sum(confs) / len(confs),
                            bbox=_bbox_union(boxes),
                            angle=_line_angle(ordered),
                        )
                    )
        pages_layout.append(PageEntry(page_number=page_num, page_entries=entries))
    return pages_layout


class GetPageEntriesForPdfFileViaDatalabQuery:
    @staticmethod
    def execute(pdf_path: str) -> list[PageEntry]:
        api_key = os.environ.get("DATALAB_API_KEY")
        if not api_key:
            raise RuntimeError("DATALAB_API_KEY is not set (env or .env).")

        url = os.environ.get("DATALAB_API_URL", _DEFAULT_URL)
        mode = os.environ.get("DATALAB_MODE", "accurate")
        timeout_s = float(os.environ.get("DATALAB_TIMEOUT", "300"))
        headers = {"X-API-Key": api_key}

        result = GetPageEntriesForPdfFileViaDatalabQuery._convert(
            pdf_path, url, mode, headers, timeout_s
        )

        html = result.get("html")
        if not html:
            raise RuntimeError("Datalab response missing 'html' output.")

        pages_layout = _parse_word_bbox_html(html)
        logger.info(f"Datalab OCR complete: {len(pages_layout)} page(s)")
        return pages_layout

    @staticmethod
    def get_html(pdf_path: str) -> str:
        api_key = os.environ.get("DATALAB_API_KEY")
        if not api_key:
            raise RuntimeError("DATALAB_API_KEY is not set (env or .env).")

        url = os.environ.get("DATALAB_API_URL", _DEFAULT_URL)
        mode = os.environ.get("DATALAB_MODE", "accurate")
        timeout_s = float(os.environ.get("DATALAB_TIMEOUT", "300"))
        headers = {"X-API-Key": api_key}

        result = GetPageEntriesForPdfFileViaDatalabQuery._convert(
            pdf_path, url, mode, headers, timeout_s, word_bboxes=False
        )

        html = result.get("html")
        if not html:
            raise RuntimeError("Datalab response missing 'html' output.")
        return html

    @staticmethod
    def _convert(pdf_path, url, mode, headers, timeout_s, word_bboxes=True) -> dict:
        """Upload the PDF, convert it, poll until complete, return the result.

        The uploaded file is deleted afterwards, whatever the outcome.
        """
        location = os.environ.get("DATALAB_PROCESSING_LOCATION", "eu")
        uploaded = _upload_file(pdf_path, url, headers, location)
        try:
            return GetPageEntriesForPdfFileViaDatalabQuery._submit_and_poll(
                uploaded["reference"], location, url, mode, headers, timeout_s, word_bboxes
            )
        finally:
            _delete_file(url, uploaded["file_id"], headers)

    @staticmethod
    def _submit_and_poll(reference, location, url, mode, headers, timeout_s, word_bboxes) -> dict:
        submit = requests.post(
            url,
            headers=headers,
            data={
                "file_url": reference,
                "processing_location": location,
                "output_format": "html",
                "word_bboxes": "true" if word_bboxes else "false",
                "paginate": "true",
                "mode": mode,
                "skip_cache": "true",
            },
        )
        submit.raise_for_status()
        submitted = submit.json()
        if not submitted.get("success"):
            raise RuntimeError(f"Datalab submit failed: {submitted.get('error')}")

        check_url = submitted["request_check_url"]
        logger.info(f"Datalab request submitted: {submitted.get('request_id')}")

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
                if not result.get("success"):
                    raise RuntimeError(f"Datalab conversion failed: {result.get('error')}")
                return result
            if status == "failed":
                _delete_result(url, submitted.get("request_id"), headers)
                raise RuntimeError(f"Datalab conversion failed: {result.get('error')}")
            if time.monotonic() > deadline:
                raise TimeoutError(f"Datalab conversion timed out after {timeout_s}s")
            time.sleep(2)
