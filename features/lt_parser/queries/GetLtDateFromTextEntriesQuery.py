from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingPrefixTextEntryFromEntriesQuery import GetBestMatchingPrefixTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery


class GetLtDateFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingPrefixTextEntryFromEntriesQuery.execute(page_entries, 'Nr.')
        if label_entry is None:
            return None
        text_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_entry)
        text = text_entry.text.strip()
        # number is overlapping the beginning of the date, assume it's executed in 20xx-xx-xx
        text = "20" + text[-8:]
        return text
