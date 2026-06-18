import unittest

from features.dnv_parser.queries.GetDnvTestsFromTextEntriesQuery import GetDnvTestsFromTextEntriesQuery


class GetDnvTestsFromTextEntriesQueryTest(unittest.TestCase):
    def test_split_report_entries_with_three_entries(self):
        text = (
            "1. GL 232154 CORR1, 2025-03-24 / "
            "2. MR145 Rev2, R.V.T.C. /UK, 2020-06-04 / "
            "3. 1128TS Rev4, TÜV Süd /D, 2022-05-03"
        )

        entries = GetDnvTestsFromTextEntriesQuery._split_report_entries(text)

        self.assertEqual([
            "GL 232154 CORR1, 2025-03-24",
            "MR145 Rev2, R.V.T.C. /UK, 2020-06-04",
            "1128TS Rev4, TÜV Süd /D, 2022-05-03",
        ], entries)

    def test_split_report_entries_with_mixed_stations(self):
        text = (
            "1. GL 201992, 2020-01-24 / "
            "2. M1027 Corr1, Cemafroid /F, 2020-09-29 / "
            "3. 1113TS, TÜV Süd /D, 2015-02-26"
        )

        entries = GetDnvTestsFromTextEntriesQuery._split_report_entries(text)

        self.assertEqual([
            "GL 201992, 2020-01-24",
            "M1027 Corr1, Cemafroid /F, 2020-09-29",
            "1113TS, TÜV Süd /D, 2015-02-26",
        ], entries)

    def test_split_report_entries_with_single_entry(self):
        text = "1. GL 252214 CORR1, 2025-03-19"

        entries = GetDnvTestsFromTextEntriesQuery._split_report_entries(text)

        self.assertEqual(["GL 252214 CORR1, 2025-03-19"], entries)


if __name__ == '__main__':
    unittest.main()
