import json
import unittest

from features.dnv_parser.queries.GetDnvCertificateFromPageEntriesQuery import GetDnvCertificateFromPageEntriesQuery
from features.ocr.dtos.PageEntry import PageEntry
from features.ocr.dtos.TextEntry import TextEntry


class GetDnvCertificateFromPageEntriesQueryTest(unittest.TestCase):
    def test_get_number(self):
        with open('test-data/GL-25 2214 710.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetDnvCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertEqual("GL-25 2214 710", certificate.number)
        self.assertEqual("DNV SE, ATP-Certification, Brooktorkai 18, 20457 Hamburg /D", certificate.issuing_authority)
        self.assertEqual("WSM000004SV022962", certificate.vin)
        self.assertEqual("IR", certificate.clazz)
        self.assertEqual("Schmitz Cargobull AG /D", certificate.assigned_by)
        self.assertEqual("61345156", certificate.insulated_box)
        self.assertEqual(1, len(certificate.tests))
        self.assertIn("0.38", certificate.k_coefficient)
        self.assertEqual("04/2031", certificate.valid_until)
        self.assertEqual("2025-04-22", certificate.date)
        self.assertIsNone(certificate.refrigeration_unit)

    def test_get_valid_until(self):
        with open('test-data/GL-25 2214 563.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetDnvCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertEqual("GL-25 2214 563", certificate.number)
        self.assertEqual("DNV SE, ATP-Certification, Brooktorkai 18, 20457 Hamburg /D", certificate.issuing_authority)
        self.assertEqual("WSM000002SV022961", certificate.vin)
        self.assertEqual("IR", certificate.clazz)
        self.assertEqual("Schmitz Cargobull AG /D", certificate.assigned_by)
        self.assertEqual("61345155", certificate.insulated_box)
        self.assertEqual(1, len(certificate.tests))
        self.assertIn("0.38", certificate.k_coefficient)
        self.assertEqual("04/2031", certificate.valid_until)
        self.assertEqual("2025-04-11", certificate.date)
        self.assertIsNone(certificate.refrigeration_unit)

    def test_not_dnv_to_return_none(self):
        with open('test-data/empty.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetDnvCertificateFromPageEntriesQuery.execute(page_entries)
        self.assertIsNone(certificate)

    def test_invalid_dnv_to_return_none(self):
        with open('test-data/GL-20 1992 5676.json', 'r', encoding='utf-8') as f:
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

    def test_get_3_pages_cert(self):
        with open('test-data/GL-23 2154 562.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetDnvCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertEqual("GL-23 2154 562", certificate.number)
        self.assertEqual("DNV SE, ATP-Certification, Brooktorkai 18, 20457 Hamburg /D", certificate.issuing_authority)
        self.assertEqual("WSM000003TV081910", certificate.vin)
        self.assertEqual("FRC", certificate.clazz)
        self.assertEqual("Schmitz Cargobull AG /D", certificate.assigned_by)
        self.assertEqual("61436753", certificate.insulated_box)
        self.assertEqual(3, len(certificate.tests))
        self.assertEqual("GL 232154 CORR1, 2025-03-24", certificate.tests[0].report_number)
        self.assertEqual("MR145 Rev2, R.V.T.C. /UK, 2020-06-04", certificate.tests[1].report_number)
        self.assertEqual("1128TS Rev4, TÜV Süd /D, 2022-05-03", certificate.tests[2].report_number)
        self.assertIn("0.37", certificate.k_coefficient)
        self.assertEqual("05/2032", certificate.valid_until)
        self.assertEqual("2026-05-08", certificate.date)
        self.assertIsNotNone(certificate.refrigeration_unit)
        self.assertEqual("GLW1546345", certificate.refrigeration_unit.serial_number)

    def test_get_DNV_GL_station(self):
        with open('test-data/GL-17 1864 9000.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetDnvCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertEqual("GL-17 1864 9000", certificate.number)
        self.assertEqual("DNV GL SE, ATP-Certification, Brooktorkai 18, 20457 Hamburg /D", certificate.issuing_authority)
        self.assertEqual("WSM0000005310262", certificate.vin)
        self.assertEqual("IR", certificate.clazz)
        self.assertEqual("Schmitz Cargobull AG /D", certificate.assigned_by)
        self.assertEqual("5310262", certificate.insulated_box)
        self.assertEqual(1, len(certificate.tests))
        self.assertIn("0.345", certificate.k_coefficient)
        self.assertEqual("03/2029", certificate.valid_until)
        self.assertEqual("2023-03-29", certificate.date)
        self.assertIsNone(certificate.refrigeration_unit)
        self.assertEqual("03.2023", certificate.insulated_box_production_date)

    def test_get_testing_station(self):
        with open('test-data/GL-26 2254 110.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetDnvCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertEqual("GL-26 2254 110", certificate.number)
        self.assertEqual("DNV SE, ATP-Certification, Brooktorkai 18, 20457 Hamburg /D", certificate.issuing_authority)
        self.assertEqual("WSM000008TV080039", certificate.vin)
        self.assertEqual("IR", certificate.clazz)
        self.assertEqual("Schmitz Cargobull AG /D", certificate.assigned_by)
        self.assertEqual("61434708", certificate.insulated_box)
        self.assertIn("0.39", certificate.k_coefficient)
        self.assertEqual("05/2032", certificate.valid_until)
        self.assertEqual("2026-05-18", certificate.date)
        self.assertIsNone(certificate.refrigeration_unit)
        self.assertEqual("05.2026", certificate.insulated_box_production_date)
        self.assertEqual(1, len(certificate.tests))

    def test_get_empty_serial_number(self):
        with open('test-data/GL-26 2254 111.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetDnvCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertEqual("GL-26 2254 111", certificate.number)
        self.assertEqual("DNV SE, ATP-Certification, Brooktorkai 18, 20457 Hamburg /D", certificate.issuing_authority)
        self.assertEqual("WSM000004TV080040", certificate.vin)
        self.assertEqual("IR", certificate.clazz)
        self.assertEqual("Schmitz Cargobull AG /D", certificate.assigned_by)
        self.assertEqual("61434710", certificate.insulated_box)
        self.assertIn("0.39", certificate.k_coefficient)
        self.assertEqual("05/2032", certificate.valid_until)
        self.assertEqual("2026-05-27", certificate.date)
        self.assertIsNone(certificate.refrigeration_unit)
        self.assertEqual("05.2026", certificate.insulated_box_production_date)
        self.assertEqual(1, len(certificate.tests))
