import json
import unittest

from features.lt_parser.queries.GetLtCertificateFromPageEntriesQuery import GetLtCertificateFromPageEntriesQuery
from features.ocr.dtos.PageEntry import PageEntry
from features.ocr.dtos.TextEntry import TextEntry


class GetLtCertificateFromPageEntriesQueryTest(unittest.TestCase):
    def test_get_certificate(self):
        with open('test-data/LTSA-01-26-0002-0003.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetLtCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertIsNotNone(certificate)
        self.assertEqual("LTSA-01-26/0002-0003", certificate.number)
        self.assertEqual("Lietuvos transporto saugos administracija, Vilnius, Lithuania", certificate.issuing_authority)
        self.assertEqual("WSM000005TB016669", certificate.vin)
        self.assertEqual("IR", certificate.clazz)
        self.assertEqual("SCHMITZ CARGOBULL BALTIC, UAB", certificate.assigned_by)
        self.assertIsNone(certificate.insulated_box)
        self.assertEqual("2026/01", certificate.insulated_box_production_date)
        self.assertIn("0.361", certificate.k_coefficient)
        self.assertEqual("01/2032", certificate.valid_until)
        self.assertEqual(1, len(certificate.tests))
        self.assertEqual("UAB MAŠINŲ BANDYMO STOTIS", certificate.tests[0].testing_station)
        self.assertEqual("159-2023, 2023-11-28", certificate.tests[0].report_number)
        self.assertIsNone(certificate.refrigeration_unit)
        self.assertEqual("2026-01-07", certificate.date)
        # print(json.dumps(certificate, cls=CustomEncoder, ensure_ascii=False, indent=2))

    def test_not_lt_to_return_none(self):
        with open('test-data/empty.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetLtCertificateFromPageEntriesQuery.execute(page_entries)
        self.assertIsNone(certificate)

    @staticmethod
    def deserializeJson(data) -> list[PageEntry]:
        page_entries = [
            PageEntry(
                page_number=page['page_number'],
                page_entries=[
                    TextEntry(
                        text=entry['text'],
                        confidence=entry['confidence'],
                        bbox=entry['bbox']
                    )
                    for entry in page['page_entries']
                ]
            )
            for page in data
        ]
        return page_entries
