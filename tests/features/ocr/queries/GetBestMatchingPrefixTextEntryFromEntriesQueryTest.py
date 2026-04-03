import random
import unittest

from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingPrefixTextEntryFromEntriesQuery import GetBestMatchingPrefixTextEntryFromEntriesQuery


class GetBestMatchingPrefixTextEntryFromEntriesQueryTest(unittest.TestCase):
    def setUp(self):
        self.text_entries = [
            TextEntry(
                text=''.join(
                    random.choices(
                        'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 ',
                        k=random.randint(10, 50),
                    )
                ),
                confidence=random.uniform(0.8, 1.0),
                bbox=[
                    random.uniform(0, 1000),
                    random.uniform(0, 1000),
                    random.uniform(1000, 2000),
                    random.uniform(1000, 2000)
                ]
            )
            for _ in range(10)
        ]

        self.entry = TextEntry(
            text="7.2 Anzugeben sind 7.2.1 die Prüfstelle / Specify the testing station DNV GL SE, ATP-Certification, Brooktorkai 18, 20457 Hamburg /D",
            confidence=random.uniform(0.8, 1.0),
            bbox=[
                random.uniform(0, 1000),
                random.uniform(0, 1000),
                random.uniform(1000, 2000),
                random.uniform(1000, 2000)
            ]
        )

        self.text_entries.append(self.entry)

    def test_prefix(self):
        result = GetBestMatchingPrefixTextEntryFromEntriesQuery.execute(
            self.text_entries,
            "7.2 Anzugeben sind 7.2.1 die Prüfstelle / Specify the testing station",
        )

        self.assertEqual(result.text, self.entry.text)

    def test_equal(self):
        result = GetBestMatchingPrefixTextEntryFromEntriesQuery.execute(
            self.text_entries,
            self.entry.text
        )

        self.assertEqual(result.text, self.entry.text)

    def test_prefix_different(self):
        result = GetBestMatchingPrefixTextEntryFromEntriesQuery.execute(
            self.text_entries,
            "7.2 Anzugeben sind 7.2.1 die Prüfstelle / Specify the station",
        )

        self.assertEqual(result.text, self.entry.text)
