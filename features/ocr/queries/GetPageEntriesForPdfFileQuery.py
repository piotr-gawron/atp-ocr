# ocr_pipeline.py
import io
import logging
import math

import cv2
import numpy as np
from PIL import Image


def _polygon_angle(polygon: list) -> float:
    """Returns baseline angle in degrees from a surya 4-point polygon."""
    p0, p1 = polygon[0], polygon[1]
    return math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))


# Skew below this magnitude (in degrees) is left uncorrected: rotating costs a
# resampling pass and below ~0.3 deg it does not meaningfully affect the
# axis-aligned bbox spatial reasoning the parsers rely on.
_MIN_SKEW_DEG = 0.3
# Skew above this is almost certainly a misdetection (e.g. a page that is mostly
# a figure/table); correcting it would do more harm than good, so we ignore it.
_MAX_SKEW_DEG = 15.0


def _estimate_skew_angle(image: Image.Image) -> float:
    """Estimates the global skew of a scanned page in degrees.

    The result is the baseline angle measured in image coordinates (y growing
    downward), so a positive value means text lines slope downward to the right.
    Because PIL's ``rotate`` is counter-clockwise in visual terms (the opposite
    sign convention), the page is corrected by rotating it by ``+angle``.
    Returns 0.0 when no reliable estimate can be made. Tuned for full-page
    300 DPI scans.
    """
    gray = np.array(image.convert("L"))

    # Binarize so text is white on a black background.
    thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]

    # Merge characters into continuous line blobs so Hough sees long, near
    # horizontal edges rather than individual glyphs.
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (35, 3))
    dilated = cv2.dilate(thresh, kernel, iterations=1)
    edges = cv2.Canny(dilated, 50, 150)

    min_line_length = gray.shape[1] // 4
    lines = cv2.HoughLinesP(
        edges,
        rho=1,
        theta=np.pi / 180,
        threshold=200,
        minLineLength=min_line_length,
        maxLineGap=20,
    )
    if lines is None:
        return 0.0

    angles = []
    for x1, y1, x2, y2 in lines[:, 0]:
        angle = math.degrees(math.atan2(y2 - y1, x2 - x1))
        # Keep only near-horizontal lines (text baselines), discard verticals
        # such as table borders.
        if -45 < angle < 45:
            angles.append(angle)

    if not angles:
        return 0.0

    # Median is robust to the handful of outliers Hough inevitably produces.
    return float(np.median(angles))


def _deskew_image(image: Image.Image) -> Image.Image:
    """Returns ``image`` rotated so its text lines are horizontal."""
    angle = _estimate_skew_angle(image)
    if abs(angle) < _MIN_SKEW_DEG or abs(angle) > _MAX_SKEW_DEG:
        logger.info(f"Image is not skewed. Angle: {angle:.2f}")
        return image

    logger.info(f"Deskewing page by {angle:.2f} deg (estimated skew {angle:.2f} deg)")
    return image.rotate(
        angle,
        resample=Image.BICUBIC,
        expand=True,
        fillcolor=(255, 255, 255),
    )


import pypdfium2 as pdfium
import tqdm as tqdm_module
from surya.detection import DetectionPredictor
from surya.foundation import FoundationPredictor
from surya.recognition import RecognitionPredictor

from features.ocr.dtos.PageEntry import PageEntry
from features.ocr.dtos.TextEntry import TextEntry

logger = logging.getLogger("app")


class _TqdmToLogger(io.StringIO):
    def write(self, buf):
        buf = buf.strip()
        if buf:
            logger.info(buf)

    def flush(self):
        pass


_orig_tqdm_init = tqdm_module.tqdm.__init__


def _patched_tqdm_init(self, *args, **kwargs):
    kwargs.setdefault("file", _TqdmToLogger())
    _orig_tqdm_init(self, *args, **kwargs)


tqdm_module.tqdm.__init__ = _patched_tqdm_init

# Load models once at startup
foundation_predictor = FoundationPredictor()
det_predictor = DetectionPredictor()
rec_predictor = RecognitionPredictor(foundation_predictor)


class GetPageEntriesForPdfFileQuery:
    @staticmethod
    def execute(pdf_path: str) -> list[PageEntry]:
        doc = pdfium.PdfDocument(pdf_path)
        pages_layout: list[PageEntry] = []
        try:
            for page_num in range(len(doc)):
                page = doc[page_num]
                image = page.render(scale=300 / 72).to_pil().convert("RGB")  # 300 DPI
                image = _deskew_image(image)

                predictions = rec_predictor(
                    [image],
                    det_predictor=det_predictor,
                    # languages = [language]
                )

                page_result = predictions[0]
                lines = [
                    TextEntry(
                        text=line.text,
                        confidence=line.confidence,
                        bbox=line.bbox,
                        angle=_polygon_angle(line.polygon)
                    )
                    for line in page_result.text_lines
                ]

                pages_layout.append(PageEntry(page_number=page_num, page_entries=lines))
        finally:
            doc.close()

        return pages_layout
