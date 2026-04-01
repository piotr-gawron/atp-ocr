from features.atp_parser.dtos.CertificateTest import CertificateTest
from features.atp_parser.exceptions.InvalidCertificateFileException import InvalidCertificateFileException
from features.atp_parser.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.atp_parser.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery
from features.ocr.dtos.PageEntry import PageEntry

from features.atp_parser.dtos.Certificate import Certificate
from features.ocr.dtos.TextEntry import TextEntry


class GetTuvTestsFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> list[CertificateTest]:
        tests = []
        label_station = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Die Prüfstelle / The testing station:')
        label_report_number = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Die Nummer(n) der Prüfberichte /')
        station_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_station)
        report_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_report_number)
        if station_entry is not None and report_entry is not None:
            tests.append(CertificateTest(station_entry.text, report_entry.text))
            for i in range(3):
                station_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, station_entry)
                report_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, report_entry)
                if station_entry is not None and report_entry is not None:
                    tests.append(CertificateTest(station_entry.text, report_entry.text))
                else:
                    break
        return tests

