from features.ocr.dtos.TextEntry import TextEntry


class GetLtCertificateNumberFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        page_entries = sorted(page_entries, key=lambda entry: entry.bbox[1])
        for page_entry in page_entries:
            if page_entry.text.startswith('LTSA-'):
                return page_entry.text
        return None
