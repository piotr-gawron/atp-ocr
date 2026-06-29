import math

from features.ocr.dtos.TextEntry import TextEntry


def _rotate_y(x: float, y: float, angle_deg: float) -> float:
    """Returns Y coordinate after de-rotating point (x,y) by angle_deg."""
    a = math.radians(-angle_deg)
    return x * math.sin(a) + y * math.cos(a)


class GetTextEntryToTheRightOfQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry], original_entry: TextEntry) -> TextEntry:
        result = None
        result_cover = 0

        angle = original_entry.angle
        original_entry_max_x = (original_entry.bbox[0] + original_entry.bbox[2]) / 2
        original_entry_min_y = _rotate_y(original_entry.bbox[0], original_entry.bbox[1], angle)
        original_entry_max_y = _rotate_y(original_entry.bbox[0], original_entry.bbox[3], angle)

        for page_entry in page_entries:
            page_entry_min_x = page_entry.bbox[0]
            page_entry_min_y = _rotate_y(page_entry.bbox[0], page_entry.bbox[1], angle)
            page_entry_max_y = _rotate_y(page_entry.bbox[0], page_entry.bbox[3], angle)

            if page_entry_min_x > original_entry_max_x and page_entry_min_y < original_entry_max_y and page_entry_max_y > original_entry_min_y:
                up_point = max(original_entry_min_y, page_entry_min_y)
                down_point = min(original_entry_max_y, page_entry_max_y)
                cover = down_point - up_point
                if result is None or cover > result_cover:
                    result = page_entry
                    result_cover = cover

        return result
