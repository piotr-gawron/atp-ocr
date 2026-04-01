from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery


class GetTuvClazzFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Wird anerkannt als I is approved as:')
        text_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_entry)
        if text_entry is not None:
            text_entry2 = GetTextEntryToTheRightOfQuery.execute(page_entries, text_entry)
            if text_entry2 is not None:
                return text_entry2.text
        return None
