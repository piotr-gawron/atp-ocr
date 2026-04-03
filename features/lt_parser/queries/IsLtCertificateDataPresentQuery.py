from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetLevenshteinDistanceQuery import GetLevenshteinDistanceQuery


class IsLtCertificateDataPresentQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> bool:
        entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'CERTIFICATE ATP SERTIFIKATAS')
        if entry is not None and GetLevenshteinDistanceQuery.execute(entry.text, 'CERTIFICATE ATP SERTIFIKATAS') < 6:
            return True
        return False
