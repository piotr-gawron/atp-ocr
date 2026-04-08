from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheBottomOfQuery import GetTextEntryToTheBottomOfQuery


class GetLtInsulatedBoxProductionDateFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Izoliuoto kėbulo: markė, modelis, serijos numeris, mėnuo ir pagaminimo metai / Isulated box: mark, model, serial number, month and year of manufacture')
        text_entry = GetTextEntryToTheBottomOfQuery.execute(page_entries, label_entry)
        if text_entry is None:
            return None
        return text_entry.text
