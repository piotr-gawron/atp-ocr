from features.atp_parser.exceptions.InvalidCertificateFileException import InvalidCertificateFileException
from features.atp_parser.queries.GetLevenshteinDistanceQuery import GetLevenshteinDistanceQuery
from features.ocr.dtos.PageEntry import PageEntry

from features.atp_parser.dtos.Certificate import Certificate
from features.ocr.dtos.TextEntry import TextEntry


class GetTextEntryToTheRightOfQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry], original_entry: TextEntry) -> TextEntry:
        result = None
        result_cover = 0

        original_entry_min_y = original_entry.bbox[1]
        original_entry_max_x = original_entry.bbox[2]
        original_entry_max_y = original_entry.bbox[3]
        for page_entry in page_entries:
            page_entry_min_x = page_entry.bbox[0]
            page_entry_min_y = page_entry.bbox[1]
            page_entry_max_y = page_entry.bbox[3]
            if page_entry_min_x > original_entry_max_x and page_entry_min_y < original_entry_max_y and page_entry_max_y > original_entry_min_y:
                up_point = max(original_entry_min_y, page_entry_min_y)
                down_point = min(original_entry_max_y, page_entry_max_y)
                cover = down_point - up_point
                if result is None or cover > result_cover:
                    result = page_entry
                    result_cover = cover

        return result
