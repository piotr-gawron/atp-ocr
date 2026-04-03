from features.atp_parser.dtos.CertificateTest import CertificateTest
from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingPrefixTextEntryFromEntriesQuery import GetBestMatchingPrefixTextEntryFromEntriesQuery
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheBottomOfQuery import GetTextEntryToTheBottomOfQuery


class GetDnvTestsFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> list[CertificateTest]:
        prefix = "7.2 Anzugeben sind 7.2.1 die Prüfstelle / Specify the testing station"
        tests = []
        label_entry = GetBestMatchingPrefixTextEntryFromEntriesQuery.execute(page_entries, prefix)
        if prefix in label_entry.text:
            name = label_entry.text.split(prefix)[1].strip()
        elif "station" in label_entry.text:
            name = label_entry.text.split("station")[1].strip()
        elif "DNV" in label_entry.text:
            name = "DNV " + label_entry.text.split("DNV")[1].strip()
        else:
            return []

        number_label = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, "7.2.3 die Nummer(n) des(r) Prüfberichts(e)")
        text_entry = GetTextEntryToTheBottomOfQuery.execute(page_entries, number_label)
        if text_entry is None:
            return []
        tests.append(CertificateTest(
            testing_station=name,
            report_number=text_entry.text.strip()
        ))
        return tests
