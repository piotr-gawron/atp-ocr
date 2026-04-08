from features.atp_parser.queries.ParseKCoefficientFromTextQuery import ParseKCoefficientFromTextQuery
from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery


class GetLtKCoefficientFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, '7.2.4. K koeficienta / the K coefficient')
        text_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_entry)
        if text_entry is None:
            return None
        return ParseKCoefficientFromTextQuery.execute(text_entry.text)
