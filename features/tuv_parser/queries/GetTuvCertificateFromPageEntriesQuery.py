from features.atp_parser.dtos.Certificate import Certificate
from features.tuv_parser.queries.GetTuvAssignedByFromTextEntriesQuery import GetTuvAssignedByFromTextEntriesQuery
from features.tuv_parser.queries.GetTuvCertificateNumberFromTextEntriesQuery import GetTuvCertificateNumberFromTextEntriesQuery
from features.tuv_parser.queries.GetTuvClazzFromTextEntriesQuery import GetTuvClazzFromTextEntriesQuery
from features.tuv_parser.queries.GetTuvDateFromTextEntriesQuery import GetTuvDateFromTextEntriesQuery
from features.tuv_parser.queries.GetTuvInsulatedBoxFromTextEntriesQuery import GetTuvInsulatedBoxFromTextEntriesQuery
from features.tuv_parser.queries.GetTuvInsulatedBoxProductionDateFromTextEntriesQuery import GetTuvInsulatedBoxProductionDateFromTextEntriesQuery
from features.tuv_parser.queries.GetTuvIssuingAuthorityFromTextEntriesQuery import GetTuvIssuingAuthorityFromTextEntriesQuery
from features.tuv_parser.queries.GetTuvKCoefficientFromTextEntriesQuery import GetTuvKCoefficientFromTextEntriesQuery
from features.tuv_parser.queries.GetTuvRefrigerationUnitFromTextEntriesQuery import GetTuvRefrigerationUnitFromTextEntriesQuery
from features.tuv_parser.queries.GetTuvTestsFromTextEntriesQuery import GetTuvTestsFromTextEntriesQuery
from features.tuv_parser.queries.GetTuvValidUntilFromTextEntriesQuery import GetTuvValidUntilFromTextEntriesQuery
from features.tuv_parser.queries.GetTuvVinFromTextEntriesQuery import GetTuvVinFromTextEntriesQuery
from features.tuv_parser.queries.IsTuvCertificateDataPresentQuery import IsTuvCertificateDataPresentQuery
from features.ocr.dtos.PageEntry import PageEntry


class GetTuvCertificateFromPageEntriesQuery:
    @staticmethod
    def execute(pages: list[PageEntry]) -> Certificate | None:
        if len(pages) != 1:
            return None

        page = pages[0]

        if not IsTuvCertificateDataPresentQuery.execute(page.page_entries):
            return None

        number = GetTuvCertificateNumberFromTextEntriesQuery.execute(page.page_entries)
        issuing_authority = GetTuvIssuingAuthorityFromTextEntriesQuery.execute(page.page_entries)
        vin = GetTuvVinFromTextEntriesQuery.execute(page.page_entries)
        clazz = GetTuvClazzFromTextEntriesQuery.execute(page.page_entries)
        assigned_by = GetTuvAssignedByFromTextEntriesQuery.execute(page.page_entries)
        insulated_box = GetTuvInsulatedBoxFromTextEntriesQuery.execute(page.page_entries)
        insulated_box_production_date = GetTuvInsulatedBoxProductionDateFromTextEntriesQuery.execute(page.page_entries)
        k_coefficient = GetTuvKCoefficientFromTextEntriesQuery.execute(page.page_entries)
        valid_until = GetTuvValidUntilFromTextEntriesQuery.execute(page.page_entries)
        date = GetTuvDateFromTextEntriesQuery.execute(page.page_entries)
        tests = GetTuvTestsFromTextEntriesQuery.execute(page.page_entries)
        refrigeration_unit = GetTuvRefrigerationUnitFromTextEntriesQuery.execute(page.page_entries)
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
                           document_type="TUV",
                           )
