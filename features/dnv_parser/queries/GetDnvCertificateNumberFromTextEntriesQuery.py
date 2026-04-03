from features.ocr.dtos.TextEntry import TextEntry


class GetDnvCertificateNumberFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry]) -> str | None:
        page_entries = sorted(page_entries, key=lambda entry: entry.bbox[1])
        number = None
        for page_entry in page_entries:
            if page_entry.text.startswith('GL-'):
                number = page_entry.text
                break
        return number
