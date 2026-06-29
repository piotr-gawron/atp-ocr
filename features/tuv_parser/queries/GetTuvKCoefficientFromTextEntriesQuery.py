import re

from features.atp_parser.queries.ParseKCoefficientFromTextQuery import ParseKCoefficientFromTextQuery
from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetBestMatchingTextEntryFromEntriesQuery import GetBestMatchingTextEntryFromEntriesQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery


class GetTuvKCoefficientFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        label_entry = GetBestMatchingTextEntryFromEntriesQuery.execute(page_entries, 'Der k-Wert / The k-coefficient:')
        text_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_entry)
        coefficient = ParseKCoefficientFromTextQuery.execute(text_entry.text)
        try:
            float(coefficient)
        except (ValueError, TypeError):
            text_entry = None
            for entry in page_entries:
                if re.match(r'^\d+[.,]\d+\s*W/m2K', entry.text):
                    text_entry = entry
                    break
            coefficient = ParseKCoefficientFromTextQuery.execute(text_entry.text) if text_entry else None

        return coefficient
