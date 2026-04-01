from features.atp_parser.exceptions.InvalidCertificateFileException import InvalidCertificateFileException
from features.atp_parser.queries.GetLevenshteinDistanceQuery import GetLevenshteinDistanceQuery
from features.ocr.dtos.PageEntry import PageEntry

from features.atp_parser.dtos.Certificate import Certificate
from features.ocr.dtos.TextEntry import TextEntry


class GetBestMatchingTextEntryFromEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry], text: str) -> TextEntry:
        result = page_entries[0]
        quality = GetLevenshteinDistanceQuery.execute(result.text, text)
        for page_entry in page_entries:
            new_quality = GetLevenshteinDistanceQuery.execute(page_entry.text, text)
            if new_quality < quality:
                result = page_entry
                quality = new_quality
        return result
