from features.atp_parser.exceptions.InvalidCertificateFileException import InvalidCertificateFileException
from features.ocr.dtos.PageEntry import PageEntry

from features.atp_parser.dtos.Certificate import Certificate
from features.ocr.dtos.TextEntry import TextEntry


class GetTuvCertificateNumberFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        page_entries = sorted(page_entries, key=lambda entry: entry.bbox[1])
        number = None
        for page_entry in page_entries:
            if page_entry.text.startswith('TUV') or page_entry.text.startswith('TÜV'):
                number = page_entry.text
                break
        return number
