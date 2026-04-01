from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetLevenshteinDistanceQuery import GetLevenshteinDistanceQuery


class IsTuvCertificateDataPresentQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> bool:
        entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'TÜV SÜD Industrie Service')
        if entry is not None and GetLevenshteinDistanceQuery.execute(entry.text, 'TÜV SÜD Industrie Service') < 6:
            return True
        return False
