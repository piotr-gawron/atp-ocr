from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetLevenshteinDistanceQuery import GetLevenshteinDistanceQuery


class IsDnvCertificateDataPresentQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> bool:
        entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'HACCP-Zertifizierung von Ferroplast Aufbauten')
        if entry is not None and GetLevenshteinDistanceQuery.execute(entry.text, 'HACCP-Zertifizierung von Ferroplast Aufbauten') < 6:
            return True
        return False
