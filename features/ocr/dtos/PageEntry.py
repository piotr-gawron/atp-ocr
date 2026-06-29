from features.ocr.dtos.TextEntry import TextEntry


class PageEntry:
    def __init__(self, page_number: int, page_entries: list[TextEntry]):
        self.page_number = page_number
        self.page_entries = page_entries

    def to_dict(self):
        return {
            "page_number": self.page_number,
            "page_entries": [
                {
                    "text": entry.text,
                    "confidence": entry.confidence,
                    "bbox": entry.bbox,
                    "angle": entry.angle,
                }
                for entry in self.page_entries
            ],
        }
