from features.atp_parser.exceptions.InvalidCertificateFileException import InvalidCertificateFileException
from features.atp_parser.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.atp_parser.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery
from features.ocr.dtos.PageEntry import PageEntry

from features.atp_parser.dtos.Certificate import Certificate
from features.ocr.dtos.TextEntry import TextEntry


class GetTuvValidUntilFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Dieses Zertifikat ist gültig bis I This certificate is valid until:')
        text_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_entry)
        if text_entry is None:
            return None
        return text_entry.text
