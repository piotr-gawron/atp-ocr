from features.lt_parser.queries.GetLtVinFromTextEntriesQuery import GetLtVinFromTextEntriesQuery
from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheBottomOfQuery import GetTextEntryToTheBottomOfQuery


class GetLtInsulatedBoxFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries,
                                                                       'Izoliuoto kėbulo: markė, modelis, serijos numeris, mėnuo ir pagaminimo metai / Isulated box: mark, model, serial number, month and year of manufacture')
        vin = GetLtVinFromTextEntriesQuery.execute(page_entries)
        if label_entry is not None:
            text_entry = GetTextEntryToTheBottomOfQuery.execute(page_entries, label_entry)
            if text_entry is None:
                return None
            insulated_box = text_entry.text.split(",")[-2].strip()
            if insulated_box == vin:
                return None
            return insulated_box
        return None
