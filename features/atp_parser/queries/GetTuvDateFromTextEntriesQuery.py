from features.atp_parser.exceptions.InvalidCertificateFileException import InvalidCertificateFileException
from features.atp_parser.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.atp_parser.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery
from features.ocr.dtos.PageEntry import PageEntry

from features.atp_parser.dtos.Certificate import Certificate
from features.ocr.dtos.TextEntry import TextEntry


class GetTuvDateFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        for page_entry in page_entries:
            if page_entry.text.lower().startswith('am / on:'):
                return page_entry.text.split(":")[1].strip()

        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Am / On:')
        if label_entry is not None:
            return label_entry.text.split(":")[1]
        return None
