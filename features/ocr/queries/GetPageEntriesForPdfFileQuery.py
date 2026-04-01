from features.atp_parser.exceptions.InvalidCertificateFileException import InvalidCertificateFileException
from features.atp_parser.queries.GetLevenshteinDistanceQuery import GetLevenshteinDistanceQuery
from features.ocr.dtos.PageEntry import PageEntry

from features.atp_parser.dtos.Certificate import Certificate
from features.ocr.dtos.TextEntry import TextEntry
# ocr_pipeline.py
import json
import fitz  # pymupdf
from PIL import Image
from surya.recognition import RecognitionPredictor
from surya.detection import DetectionPredictor
from surya.foundation import FoundationPredictor

from features.ocr.dtos.PageEntry import PageEntry
from features.ocr.dtos.TextEntry import TextEntry
from utils.CustomEncoder import CustomEncoder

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
                det_predictor = det_predictor,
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

        return  pages_layout