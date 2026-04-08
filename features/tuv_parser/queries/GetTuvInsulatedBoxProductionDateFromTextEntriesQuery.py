from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery


class GetTuvInsulatedBoxProductionDateFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Wärmegedämmter Aufbau / Insulated box:')
        text_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_entry)
        if text_entry is None:
            return None

        result = text_entry.text
        if "," in result:
            parts = result.split(",")
            if len(parts) >= 2:
                result = parts[2].strip()
        result = result.replace("-", ".")
        return result
