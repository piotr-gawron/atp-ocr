from features.ocr.dtos.TextEntry import TextEntry


class GetTextEntriesToTheBottomOfQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry], original_entry: TextEntry) -> list[TextEntry]:
        result = []

        original_entry_min_x = original_entry.bbox[0]
        original_entry_max_x = original_entry.bbox[2]
        original_entry_max_y = original_entry.bbox[3]
        original_entry_min_y = original_entry.bbox[1]
        for page_entry in page_entries:
            page_entry_min_x = page_entry.bbox[0]
            page_entry_min_y = page_entry.bbox[1]
            page_entry_max_x = page_entry.bbox[2]

            if page_entry_min_y > original_entry_min_y and page_entry_min_x < original_entry_max_x and page_entry_max_x > original_entry_min_x:
                result.append(page_entry)

        return result
