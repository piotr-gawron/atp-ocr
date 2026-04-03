from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery


class GetLtIssuingAuthorityFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, '1. Sertifikatą išduodanti įstaiga / Issuing authority')
        text_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_entry)
        if text_entry is None:
            return None
        return text_entry.text
