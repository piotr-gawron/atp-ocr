import re

from features.atp_parser.dtos.CertificateTest import CertificateTest
from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingPrefixTextEntryFromEntriesQuery import GetBestMatchingPrefixTextEntryFromEntriesQuery
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntriesToTheBottomOfQuery import GetTextEntriesToTheBottomOfQuery


class GetDnvTestsFromTextEntriesQuery:
    @staticmethod
    def _split_report_entries(text: str) -> list[str]:
        entries = re.split(r"/(?=\s*\d+\.\s)", text)
        return [re.sub(r"^\s*\d+\.\s*", "", entry).strip() for entry in entries]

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
        if number_label is not None:
            text_entries = GetTextEntriesToTheBottomOfQuery.execute(page_entries, number_label)
            text_entry = None
            for entry in text_entries:
                if entry.text.startswith("1. GL") and text_entry is None:
                    text_entry = entry
            if text_entry is not None:
                for report_number in GetDnvTestsFromTextEntriesQuery._split_report_entries(text_entry.text):
                    tests.append(CertificateTest(
                        testing_station=name,
                        report_number=report_number
                    ))
        return tests
