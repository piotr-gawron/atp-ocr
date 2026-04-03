from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingPrefixTextEntryFromEntriesQuery import GetBestMatchingPrefixTextEntryFromEntriesQuery


class GetLtVinFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        prefix = 'Transporto priemonės identifikavimo numeris / Vehicle identification number'
        entry = GetBestMatchingPrefixTextEntryFromEntriesQuery.execute(page_entries, prefix)
        if entry is None:
            return None
        return entry.text.split(' ')[-1].strip()
