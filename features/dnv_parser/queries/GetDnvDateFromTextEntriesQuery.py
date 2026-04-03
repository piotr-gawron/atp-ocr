from features.ocr.dtos.TextEntry import TextEntry


class GetDnvDateFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        return None
