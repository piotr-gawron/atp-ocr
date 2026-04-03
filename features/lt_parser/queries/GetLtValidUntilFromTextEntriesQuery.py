from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingPrefixTextEntryFromEntriesQuery import GetBestMatchingPrefixTextEntryFromEntriesQuery


class GetLtValidUntilFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        entry = GetBestMatchingPrefixTextEntryFromEntriesQuery.execute(page_entries, '8. Sertifikatas galioja iki / This certificate is valid until')
        if entry is None:
            return None
        return entry.text.split(' ')[-1].strip()
