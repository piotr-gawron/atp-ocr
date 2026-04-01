from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetLevenshteinDistanceQuery import GetLevenshteinDistanceQuery


class GetBestMatchingTextEntryFromEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry], text: str) -> TextEntry:
        result = page_entries[0]
        quality = GetLevenshteinDistanceQuery.execute(result.text, text)
        for page_entry in page_entries:
            new_quality = GetLevenshteinDistanceQuery.execute(page_entry.text, text)
            if new_quality < quality:
                result = page_entry
                quality = new_quality
        return result
