# ocr_pipeline.py
import io
import logging

import fitz  # pymupdf
import tqdm as tqdm_module
from PIL import Image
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
        doc = fitz.open(pdf_path)
        pages_layout: list[PageEntry] = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            mat = fitz.Matrix(300 / 72, 300 / 72)  # 300 DPI
            pix = page.get_pixmap(matrix=mat)
            image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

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
                    bbox=line.bbox
                )
                for line in page_result.text_lines
            ]

            pages_layout.append(PageEntry(page_number=page_num, page_entries=lines))

        return pages_layout
