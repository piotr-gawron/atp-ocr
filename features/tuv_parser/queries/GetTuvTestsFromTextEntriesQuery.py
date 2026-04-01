from features.atp_parser.dtos.CertificateTest import CertificateTest
from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery
from features.tuv_parser.queries.GetTuvTestingStationFromTextEntriesQuery import GetTuvTestingStationFromTextEntriesQuery


class GetTuvTestsFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> list[CertificateTest]:
        tests = []
        label_station = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Die Prüfstelle / The testing station:')
        label_nature = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, "Die Art der Prüfung / The nature of the tests")
        label_report_number = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Die Nummer(n) der Prüfberichte /')
        station_entries = GetTuvTestingStationFromTextEntriesQuery.execute(page_entries, label_station, label_nature)
        report_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_report_number)
        if len(station_entries) > 0 and report_entry is not None:
            station_text = ' '.join(entry.text for entry in station_entries)
            tests.append(CertificateTest(station_text, report_entry.text))

            for i in range(3):
                station_entries = GetTuvTestingStationFromTextEntriesQuery.execute(page_entries, station_entries[0], label_nature)
                report_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, report_entry)
                if station_entries is not None and report_entry is not None:
                    station_text = ' '.join(entry.text for entry in station_entries)
                    tests.append(CertificateTest(station_text, report_entry.text))
                else:
                    break
        return tests
