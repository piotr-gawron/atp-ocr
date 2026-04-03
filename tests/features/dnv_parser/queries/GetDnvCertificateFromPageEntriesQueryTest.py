import json
import unittest

from features.dnv_parser.queries.GetDnvCertificateFromPageEntriesQuery import GetDnvCertificateFromPageEntriesQuery
from features.ocr.dtos.PageEntry import PageEntry
from features.ocr.dtos.TextEntry import TextEntry


class GetTuvCertificateFromPageEntriesQueryTest(unittest.TestCase):
    def test_get_number(self):
        with open('test-data/GL-20 1992 5676.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetDnvCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertEqual("GL-20 1992 5676", certificate.number)
        self.assertEqual("DNV SE, ATP-Certification, Brooktorkai 18, 20457 Hamburg /D", certificate.issuing_authority)
        self.assertEqual("WSM000001SV022630", certificate.vin)
        self.assertEqual("FRC", certificate.clazz)
        self.assertEqual("Schmitz Cargobull AG /D", certificate.assigned_by)
        self.assertEqual("61396975, SCB, SKO 24/L - 13.4 FP 65, 10/2025", certificate.insulated_box)
        self.assertEqual(1, len(certificate.tests))
        self.assertIn("0.374", certificate.k_coefficient)
        self.assertIsNone(certificate.valid_until)
        self.assertIsNone(certificate.date)
        self.assertIsNotNone(certificate.refrigeration_unit)
        self.assertEqual(3, len(certificate.refrigeration_unit.power))

    def test_not_dnv_to_return_none(self):
        with open('test-data/empty.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetDnvCertificateFromPageEntriesQuery.execute(page_entries)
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
