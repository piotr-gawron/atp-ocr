from features.ocr.dtos.TextEntry import TextEntry


class GetDnvValidUntilFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        return None
