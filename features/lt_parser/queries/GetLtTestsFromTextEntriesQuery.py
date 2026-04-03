from features.atp_parser.dtos.CertificateTest import CertificateTest
from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingPrefixTextEntryFromEntriesQuery import GetBestMatchingPrefixTextEntryFromEntriesQuery
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery


class GetLtTestsFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> list[CertificateTest]:
        station_prefix = '7.2.1. bandymo stotį / the testing station'
        station_label = GetBestMatchingPrefixTextEntryFromEntriesQuery.execute(page_entries, station_prefix)
        if station_prefix not in station_label.text and 'testing station' not in station_label.text:
            return []
        name = station_label.text.split('testing station')[-1].strip() if 'testing station' in station_label.text else station_label.text.split(station_prefix)[-1].strip()

        report_label = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, '7.2.3. ataskaitos (-ų) numerį (-ius) / the number(s) of the report(s)')
        report_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, report_label)
        if report_entry is None:
            return []

        return [CertificateTest(testing_station=name, report_number=report_entry.text.strip())]
