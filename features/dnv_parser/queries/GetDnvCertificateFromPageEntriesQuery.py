from features.atp_parser.dtos.Certificate import Certificate, DocumentType
from features.dnv_parser.queries.GetDnvAssignedByFromTextEntriesQuery import GetDnvAssignedByFromTextEntriesQuery
from features.dnv_parser.queries.GetDnvCertificateNumberFromTextEntriesQuery import GetDnvCertificateNumberFromTextEntriesQuery
from features.dnv_parser.queries.GetDnvClazzFromTextEntriesQuery import GetDnvClazzFromTextEntriesQuery
from features.dnv_parser.queries.GetDnvDateFromTextEntriesQuery import GetDnvDateFromTextEntriesQuery
from features.dnv_parser.queries.GetDnvInsulatedBoxFromTextEntriesQuery import GetDnvInsulatedBoxFromTextEntriesQuery
from features.dnv_parser.queries.GetDnvInsulatedBoxProductionDateFromTextEntriesQuery import GetDnvInsulatedBoxProductionDateFromTextEntriesQuery
from features.dnv_parser.queries.GetDnvIssuingAuthorityFromTextEntriesQuery import GetDnvIssuingAuthorityFromTextEntriesQuery
from features.dnv_parser.queries.GetDnvKCoefficientFromTextEntriesQuery import GetDnvKCoefficientFromTextEntriesQuery
from features.dnv_parser.queries.GetDnvRefrigerationUnitFromTextEntriesQuery import GetDnvRefrigerationUnitFromTextEntriesQuery
from features.dnv_parser.queries.GetDnvTestsFromTextEntriesQuery import GetDnvTestsFromTextEntriesQuery
from features.dnv_parser.queries.GetDnvValidUntilFromTextEntriesQuery import GetDnvValidUntilFromTextEntriesQuery
from features.dnv_parser.queries.GetDnvVinFromTextEntriesQuery import GetDnvVinFromTextEntriesQuery
from features.dnv_parser.queries.IsDnvCertificateDataPresentQuery import IsDnvCertificateDataPresentQuery
from features.ocr.dtos.PageEntry import PageEntry


class GetDnvCertificateFromPageEntriesQuery:
    @staticmethod
    def execute(pages: list[PageEntry]) -> Certificate | None:
        if len(pages) != 2 and len(pages) != 3:
            return None

        page_entries = pages[0].page_entries
        max_y = 0
        for page_entry in page_entries:
            max_y = max(max_y, page_entry.bbox[3])
        for page_entry in pages[1].page_entries:
            page_entry.bbox[1] += max_y
            page_entry.bbox[3] += max_y
            page_entries.append(page_entry)

        if not IsDnvCertificateDataPresentQuery.execute(page_entries):
            return None

        number = GetDnvCertificateNumberFromTextEntriesQuery.execute(pages[0].page_entries)
        issuing_authority = GetDnvIssuingAuthorityFromTextEntriesQuery.execute(pages[0].page_entries)
        vin = GetDnvVinFromTextEntriesQuery.execute(pages[0].page_entries)
        clazz = GetDnvClazzFromTextEntriesQuery.execute(pages[0].page_entries)
        assigned_by = GetDnvAssignedByFromTextEntriesQuery.execute(pages[0].page_entries)
        insulated_box = GetDnvInsulatedBoxFromTextEntriesQuery.execute(pages[0].page_entries)
        insulated_box_production_date = GetDnvInsulatedBoxProductionDateFromTextEntriesQuery.execute(pages[0].page_entries)
        k_coefficient = GetDnvKCoefficientFromTextEntriesQuery.execute(pages[0].page_entries)
        valid_until = GetDnvValidUntilFromTextEntriesQuery.execute(pages[0].page_entries)
        date = GetDnvDateFromTextEntriesQuery.execute(pages[0].page_entries)
        tests = GetDnvTestsFromTextEntriesQuery.execute(pages[0].page_entries)
        refrigeration_unit = GetDnvRefrigerationUnitFromTextEntriesQuery.execute(pages[0].page_entries)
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
                           document_type=DocumentType.DNV,
                           )
