from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetLevenshteinDistanceQuery import GetLevenshteinDistanceQuery


class IsDnvCertificateDataPresentQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> bool:
        entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'DNV SE ATP-Certification')
        if entry is not None and GetLevenshteinDistanceQuery.execute(entry.text, 'DNV SE ATP-Certification') < 6:
            return True
        entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'DNV GL SE ATP-Certification')
        if entry is not None and GetLevenshteinDistanceQuery.execute(entry.text, 'DNV GL SE ATP-Certification') < 6:
            return True
        entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'E-Mail: atp@dnv.com, www.atp-pruefstelle.de')
        if entry is not None and GetLevenshteinDistanceQuery.execute(entry.text, 'E-Mail: atp@dnv.com, www.atp-pruefstelle.de') < 6:
            return True
        return False
