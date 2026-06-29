import json
import unittest

from features.ocr.dtos.PageEntry import PageEntry
from features.ocr.dtos.TextEntry import TextEntry
from features.tuv_parser.queries.GetTuvCertificateFromPageEntriesQuery import GetTuvCertificateFromPageEntriesQuery


class GetTuvCertificateFromPageEntriesQueryTest(unittest.TestCase):
    def test_get_number(self):
        with open('test-data/TUV36-37300294.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetTuvCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertIsNotNone(certificate)

        self.assertEqual("TÜV 36-37300294", certificate.number)
        self.assertEqual("TÜV SÜD Industrie Service GmbH, ATP-INCERT-Stelle", certificate.issuing_authority)
        self.assertEqual("WSM000009TV058597", certificate.vin)
        self.assertEqual("IR", certificate.clazz)
        self.assertEqual("Schmitz Cargobull AG", certificate.assigned_by)
        self.assertEqual("61404233", certificate.insulated_box)
        self.assertEqual(2, len(certificate.tests))
        self.assertIn("0.39", certificate.k_coefficient)
        self.assertEqual("01.2032", certificate.valid_until)
        self.assertEqual("07.01.2026", certificate.date)

    def test_vin_in_separate_text(self):
        with open('test-data/TUV36-37300847.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetTuvCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertIsNotNone(certificate)

        self.assertEqual("WSM000007TV068352", certificate.vin)

    def test_problematic_refrigeration_unit(self):
        with open('test-data/TUV36-37300322.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetTuvCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertIsNotNone(certificate)
        self.assertIsNone(certificate.refrigeration_unit)
        self.assertEqual("WSM00000XTV060648", certificate.vin)

    def test_refrigeration_unit(self):
        with open('test-data/TUV36-37300817.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetTuvCertificateFromPageEntriesQuery.execute(page_entries)
        self.assertIsNotNone(certificate.refrigeration_unit)
        self.assertEqual(3, len(certificate.refrigeration_unit.power))

    def test_tow_lines_in_testing_station(self):
        with open('test-data/TUV36-37300817.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetTuvCertificateFromPageEntriesQuery.execute(page_entries)
        self.assertEqual(3, len(certificate.tests))
        self.assertEqual("TÜV SÜD Industrie Service GmbH", certificate.tests[2].testing_station)

        # print(json.dumps(certificate, cls=CustomEncoder, ensure_ascii=False, indent=2))

    def test_refrigeration_unit_normalization_issue(self):
        with open('test-data/TUV36-37300845.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetTuvCertificateFromPageEntriesQuery.execute(page_entries)
        self.assertIsNotNone(certificate.refrigeration_unit)
        self.assertEqual("SLXi 300", certificate.refrigeration_unit.type)

    def test_not_tuv_to_return_none(self):
        with open('test-data/empty.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetTuvCertificateFromPageEntriesQuery.execute(page_entries)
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
                        bbox=entry['bbox'],
                        angle=entry.get('angle', 0.0)
                    )
                    for entry in page['page_entries']
                ]
            )
            for page in data
        ]
        return page_entries

    def test_hand_writing_clazz_problem(self):
        with open('test-data/TUV36-36955454.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetTuvCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertIsNotNone(certificate)

        self.assertEqual("TÜV 36-36955454", certificate.number)
        self.assertEqual("TÜV SÜD Industrie Service GmbH, ATP-INCERT-Stelle", certificate.issuing_authority)
        self.assertEqual("WSM000003SV018983", certificate.vin)
        self.assertEqual("IR", certificate.clazz)
        self.assertEqual("Schmitz Cargobull AG", certificate.assigned_by)
        self.assertEqual("61339740", certificate.insulated_box)
        self.assertEqual(1, len(certificate.tests))
        self.assertIn("0.39", certificate.k_coefficient)
        self.assertEqual("03.2031", certificate.valid_until)
        self.assertEqual("10.03.2025", certificate.date)
        self.assertEqual("03.2025", certificate.insulated_box_production_date)

    def test_get_certificate_out_of_range(self):
        with open('test-data/TUV36-37490450.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        page_entries = self.deserializeJson(data)

        certificate = GetTuvCertificateFromPageEntriesQuery.execute(page_entries)

        self.assertIsNotNone(certificate)

        self.assertEqual("TÜV 36-37490450", certificate.number)
        self.assertEqual("TÜV SÜD Industrie Service GmbH, ATP-INCERT-Stelle", certificate.issuing_authority)
        self.assertEqual("WSM000006TV074515", certificate.vin)
        self.assertEqual("FRC", certificate.clazz)
        self.assertEqual("Schmitz Cargobull AG", certificate.assigned_by)
        self.assertEqual("61426578", certificate.insulated_box)

        self.assertEqual(3, len(certificate.tests))
        self.assertEqual("TÜV SÜD Industrie Service GmbH", certificate.tests[0].testing_station)
        self.assertEqual("3749T, 16.03.2022,", certificate.tests[0].report_number)
        self.assertEqual("Cemafroid SNC", certificate.tests[1].testing_station)
        self.assertEqual("M1128, 12.06.2023", certificate.tests[1].report_number)
        self.assertEqual("TÜV SÜD Industrie Service GmbH", certificate.tests[2].testing_station)
        self.assertEqual("1128TS Rev4, 03.05.2022", certificate.tests[2].report_number)
        self.assertIn("0.39", certificate.k_coefficient)
        self.assertEqual("04.2032", certificate.valid_until)
        self.assertEqual("16.04.2026", certificate.date)
        self.assertEqual("04.2026", certificate.insulated_box_production_date)
