from features.ocr.dtos.TextEntry import TextEntry


class GetTextEntryToTheBottomOfQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry], original_entry: TextEntry) -> TextEntry | None:
        result = None
        result_cover = 0

        original_entry_min_x = original_entry.bbox[0]
        original_entry_max_x = original_entry.bbox[2]
        original_entry_max_y = original_entry.bbox[3]
        for page_entry in page_entries:
            page_entry_min_x = page_entry.bbox[0]
            page_entry_min_y = page_entry.bbox[1]
            page_entry_max_x = page_entry.bbox[2]

            if page_entry_min_y > original_entry_max_y and page_entry_min_x < original_entry_max_x and page_entry_max_x > original_entry_min_x:
                left_point = max(original_entry_min_x, page_entry_min_x)
                right_point = min(original_entry_max_x, page_entry_max_x)
                cover = (right_point - left_point) / (page_entry_max_x - page_entry_min_x)
                if result is None or cover > result_cover:
                    result = page_entry
                    result_cover = cover

        return result
