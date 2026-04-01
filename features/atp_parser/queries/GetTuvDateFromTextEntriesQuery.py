from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery


class GetTuvDateFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        for page_entry in page_entries:
            if page_entry.text.lower().startswith('am / on:'):
                return page_entry.text.split(":")[1].strip()

        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Am / On:')
        if label_entry is not None and ":" in label_entry.text:
            return label_entry.text.split(":")[1]
        return None
