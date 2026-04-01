import json
import unittest

from features.atp_parser.queries.GetTuvCertificateFromPageEntriesQuery import GetCertificateFromPageEntriesQuery
from features.ocr.dtos.PageEntry import PageEntry
from features.ocr.dtos.TextEntry import TextEntry
from utils.CustomEncoder import CustomEncoder


class GetCertificateFromPageEntriesQueryTest(unittest.TestCase):
    def test_get_number(self):
        with open('test-data/TUV36-37300294.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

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

        certificate = GetCertificateFromPageEntriesQuery.execute(page_entries)
        print(json.dumps(certificate, cls=CustomEncoder, ensure_ascii=False, indent=2))

        self.assertEqual("TÜV 36-37300294", certificate.number)
        self.assertEqual("TÜV SÜD Industrie Service GmbH, ATP-INCERT-Stelle", certificate.issuing_authority)
        self.assertEqual("WSM000009TV058597", certificate.vin)
        self.assertEqual("IR", certificate.clazz)
        self.assertEqual("Schmitz Cargobull AG", certificate.assigned_by)
        self.assertEqual("SCB.S3B, 61404233, 01-2026", certificate.insulated_box)
        self.assertEqual(2, len(certificate.tests))
        self.assertIn("0.39", certificate.k_coefficient)
        self.assertEqual("01-2032", certificate.valid_until)
        self.assertEqual("07.01.2026", certificate.date)

    def test_refrigeration_unit(self):
        with open('test-data/TUV36-37300817.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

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

        certificate = GetCertificateFromPageEntriesQuery.execute(page_entries)
        self.assertIsNotNone(certificate.refrigeration_unit)
        self.assertEqual(3, len(certificate.refrigeration_unit.power))
        print(json.dumps(certificate, cls=CustomEncoder, ensure_ascii=False, indent=2))

    def test_refrigeration_unit_normalization_issue(self):
        with open('test-data/TUV36-37300845.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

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

        certificate = GetCertificateFromPageEntriesQuery.execute(page_entries)
        self.assertIsNotNone(certificate.refrigeration_unit)
        self.assertEqual("SLXi 300", certificate.refrigeration_unit.type)
