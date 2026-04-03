from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery


class GetDnvClazzFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Wird anerkannt als')
        text_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_entry)
        if text_entry is None:
            return None
        if "Klasse " in text_entry.text:
            return text_entry.text.split("Klasse ")[1].strip()
        return None
