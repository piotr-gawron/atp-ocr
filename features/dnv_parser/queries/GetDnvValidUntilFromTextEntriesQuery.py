from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingPrefixTextEntryFromEntriesQuery import GetBestMatchingPrefixTextEntryFromEntriesQuery


class GetDnvValidUntilFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        entry = GetBestMatchingPrefixTextEntryFromEntriesQuery.execute(page_entries, "8. Diese Bescheinigung gilt bis zum")
        if entry is None:
            return None
        return entry.text.split(" ")[-1].strip()
