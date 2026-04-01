from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery


class GetTuvVinFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Fahrgestellnummer/ Vehicle identification number:')
        if label_entry is None or ":" not in label_entry.text:
            return None
        return label_entry.text.split(":")[1].strip()
