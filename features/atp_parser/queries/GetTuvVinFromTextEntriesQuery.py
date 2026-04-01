from features.atp_parser.exceptions.InvalidCertificateFileException import InvalidCertificateFileException
from features.atp_parser.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.atp_parser.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery
from features.ocr.dtos.PageEntry import PageEntry

from features.atp_parser.dtos.Certificate import Certificate
from features.ocr.dtos.TextEntry import TextEntry


class GetTuvVinFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Fahrgestellnummer/ Vehicle identification number:')
        return label_entry.text.split(":")[1].strip()
