from features.atp_parser.dtos.CertificateTest import CertificateTest
from features.atp_parser.dtos.PowerEntry import PowerEntry
from features.atp_parser.dtos.RefrigerationUnit import RefrigerationUnit
from features.atp_parser.exceptions.InvalidCertificateFileException import InvalidCertificateFileException
from features.atp_parser.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.atp_parser.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery
from features.ocr.dtos.PageEntry import PageEntry

from features.atp_parser.dtos.Certificate import Certificate
from features.ocr.dtos.TextEntry import TextEntry


class GetTuvRefrigerationUnitFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> RefrigerationUnit | None:
        label_type = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Typ / Type:')
        type_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_type)
        if type_entry is not None:
            label_sn = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 's/n')
            sn_entry =GetTextEntryToTheRightOfQuery.execute(page_entries, label_sn)
            serial_number = None
            power_entries = []
            if sn_entry is not None:
                serial_number = sn_entry.text

            for temperature in range(10, -41, -5):
                temp_str = str(temperature)+'°C'
                label_temperature = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, temp_str)
                if label_temperature is not None and label_temperature.text == temp_str:
                    power_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_temperature)
                    power_entries.append(PowerEntry(temperature=temp_str, power=power_entry.text))

            return RefrigerationUnit(
                type = type_entry.text,
                serial_number=serial_number,
                power=power_entries
            )
        return None

