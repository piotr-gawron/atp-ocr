from features.atp_parser.dtos.PowerEntry import PowerEntry
from features.atp_parser.dtos.RefrigerationUnit import RefrigerationUnit
from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingPrefixTextEntryFromEntriesQuery import GetBestMatchingPrefixTextEntryFromEntriesQuery
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetLevenshteinDistanceQuery import GetLevenshteinDistanceQuery
from features.ocr.queries.GetTextEntriesToTheBottomOfQuery import GetTextEntriesToTheBottomOfQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery


class GetDnvRefrigerationUnitFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> RefrigerationUnit | None:
        power_entries = []
        serial_number = None
        refrigerator_unit_type = None
        for temperature in range(10, -41, -5):
            temp_str = str(temperature) + ' °C'
            label_temperature = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, temp_str)
            if label_temperature is not None and label_temperature.text.replace(" ", "") == temp_str.replace(" ", ""):
                power_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_temperature)
                power_entries.append(PowerEntry(temperature=temp_str, power=power_entry.text))

        number_label = GetBestMatchingPrefixTextEntryFromEntriesQuery.execute(page_entries, "6.1.1 unabhängig / independent")
        if number_label is not None and number_label.text.startswith("6.1.1"):
            text_entries = GetTextEntriesToTheBottomOfQuery.execute(page_entries, number_label)
            text_entry = None
            for entry in text_entries:
                if (entry.text.startswith("7.")
                        or entry.text.startswith("6.")
                        or GetLevenshteinDistanceQuery.execute(
                            entry.text, "Grundlage der Ausstellung der Bescheinigung / Basis of issue of certificate.") < 6):
                    break
                else:
                    text_entry = entry
            if text_entry is not None:
                parts = text_entry.text.split(",")
                serial_number = parts[-2].strip() if len(parts) >= 2 else parts[-1].strip()
                refrigerator_unit_type = parts[0]

        if len(power_entries) > 0 or serial_number is not None:
            return RefrigerationUnit(
                type=refrigerator_unit_type,
                serial_number=serial_number,
                power=power_entries
            )
        return None
