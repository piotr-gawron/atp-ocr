from features.atp_parser.dtos.Certificate import Certificate, DocumentType
from features.lt_parser.queries.GetLtAssignedByFromTextEntriesQuery import GetLtAssignedByFromTextEntriesQuery
from features.lt_parser.queries.GetLtCertificateNumberFromTextEntriesQuery import GetLtCertificateNumberFromTextEntriesQuery
from features.lt_parser.queries.GetLtClazzFromTextEntriesQuery import GetLtClazzFromTextEntriesQuery
from features.lt_parser.queries.GetLtDateFromTextEntriesQuery import GetLtDateFromTextEntriesQuery
from features.lt_parser.queries.GetLtInsulatedBoxFromTextEntriesQuery import GetLtInsulatedBoxFromTextEntriesQuery
from features.lt_parser.queries.GetLtInsulatedBoxProductionDateFromTextEntriesQuery import GetLtInsulatedBoxProductionDateFromTextEntriesQuery
from features.lt_parser.queries.GetLtIssuingAuthorityFromTextEntriesQuery import GetLtIssuingAuthorityFromTextEntriesQuery
from features.lt_parser.queries.GetLtKCoefficientFromTextEntriesQuery import GetLtKCoefficientFromTextEntriesQuery
from features.lt_parser.queries.GetLtRefrigerationUnitFromTextEntriesQuery import GetLtRefrigerationUnitFromTextEntriesQuery
from features.lt_parser.queries.GetLtTestsFromTextEntriesQuery import GetLtTestsFromTextEntriesQuery
from features.lt_parser.queries.GetLtValidUntilFromTextEntriesQuery import GetLtValidUntilFromTextEntriesQuery
from features.lt_parser.queries.GetLtVinFromTextEntriesQuery import GetLtVinFromTextEntriesQuery
from features.lt_parser.queries.IsLtCertificateDataPresentQuery import IsLtCertificateDataPresentQuery
from features.ocr.dtos.PageEntry import PageEntry


class GetLtCertificateFromPageEntriesQuery:
    @staticmethod
    def execute(pages: list[PageEntry]) -> Certificate | None:
        if len(pages) != 1:
            return None

        page_entries = pages[0].page_entries

        if not IsLtCertificateDataPresentQuery.execute(page_entries):
            return None

        number = GetLtCertificateNumberFromTextEntriesQuery.execute(pages[0].page_entries)
        issuing_authority = GetLtIssuingAuthorityFromTextEntriesQuery.execute(pages[0].page_entries)
        vin = GetLtVinFromTextEntriesQuery.execute(pages[0].page_entries)
        clazz = GetLtClazzFromTextEntriesQuery.execute(pages[0].page_entries)
        assigned_by = GetLtAssignedByFromTextEntriesQuery.execute(pages[0].page_entries)
        insulated_box = GetLtInsulatedBoxFromTextEntriesQuery.execute(pages[0].page_entries)
        insulated_box_production_date = GetLtInsulatedBoxProductionDateFromTextEntriesQuery.execute(pages[0].page_entries)
        k_coefficient = GetLtKCoefficientFromTextEntriesQuery.execute(pages[0].page_entries)
        valid_until = GetLtValidUntilFromTextEntriesQuery.execute(pages[0].page_entries)
        date = GetLtDateFromTextEntriesQuery.execute(pages[0].page_entries)
        tests = GetLtTestsFromTextEntriesQuery.execute(pages[0].page_entries)
        refrigeration_unit = GetLtRefrigerationUnitFromTextEntriesQuery.execute(pages[0].page_entries)
        return Certificate(number=number,
                           issuing_authority=issuing_authority,
                           vin=vin,
                           clazz=clazz,
                           assigned_by=assigned_by,
                           insulated_box=insulated_box,
                           insulated_box_production_date=insulated_box_production_date,
                           tests=tests,
                           k_coefficient=k_coefficient,
                           valid_until=valid_until,
                           date=date,
                           refrigeration_unit=refrigeration_unit,
                           document_type=DocumentType.LT,
                           )
