from features.atp_parser.dtos.Certificate import Certificate
from features.dnv_parser.queries.GetDnvCertificateFromPageEntriesQuery import GetDnvCertificateFromPageEntriesQuery
from features.ocr.dtos.PageEntry import PageEntry
from features.tuv_parser.queries.GetTuvCertificateFromPageEntriesQuery import GetTuvCertificateFromPageEntriesQuery


class GetCertificateFromPageEntriesQuery:
    @staticmethod
    def execute(pages: list[PageEntry]) -> Certificate | None:
        certificate = GetTuvCertificateFromPageEntriesQuery.execute(pages=pages)
        if certificate is None:
            certificate = GetDnvCertificateFromPageEntriesQuery.execute(pages=pages)
        return certificate
