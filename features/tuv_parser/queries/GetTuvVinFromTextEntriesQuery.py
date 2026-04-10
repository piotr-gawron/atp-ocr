from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingPrefixTextEntryFromEntriesQuery import GetBestMatchingPrefixTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery


class GetTuvVinFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingPrefixTextEntryFromEntriesQuery.execute(page_entries, 'Fahrgestellnummer/ Vehicle identification number:')
        if label_entry is None:
            return None

        if ":" not in label_entry.text:
            vin = ''
        else:
            vin = label_entry.text.split(":")[1].strip()
            
        if vin == '':
            vin_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_entry)
            if vin_entry is not None:
                vin = vin_entry.text.strip()
        return vin
