from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingPrefixTextEntryFromEntriesQuery import GetBestMatchingPrefixTextEntryFromEntriesQuery


class GetDnvDateFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        entry = GetBestMatchingPrefixTextEntryFromEntriesQuery.execute(page_entries, "10. Datum/on ")
        if entry is None:
            return None
        date = entry.text.split(" ")[-1].strip()
        return date
