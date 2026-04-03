from features.atp_parser.dtos.PowerEntry import PowerEntry
from features.atp_parser.dtos.RefrigerationUnit import RefrigerationUnit
from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery


class GetDnvRefrigerationUnitFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> RefrigerationUnit | None:
        power_entries = []
        for temperature in range(10, -41, -5):
            temp_str = str(temperature) + ' °C'
            label_temperature = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, temp_str)
            if label_temperature is not None and label_temperature.text.replace(" ", "") == temp_str.replace(" ", ""):
                power_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_temperature)
                power_entries.append(PowerEntry(temperature=temp_str, power=power_entry.text))
        if len(power_entries) > 0:
            return RefrigerationUnit(
                type=None,
                serial_number=None,
                power=power_entries
            )
        return None
