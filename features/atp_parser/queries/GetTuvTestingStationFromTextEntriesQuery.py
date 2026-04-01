from features.ocr.dtos.TextEntry import TextEntry
from features.ocr.queries.GetTextEntryToTheBottomOfQuery import GetTextEntryToTheBottomOfQuery
from features.ocr.queries.GetTextEntryToTheRightOfQuery import GetTextEntryToTheRightOfQuery


class GetTuvTestingStationFromTextEntriesQuery:
    @staticmethod
    def execute(page_entries: list[TextEntry], label_station: TextEntry, label_nature: TextEntry) -> list[TextEntry]:
        texts = []
        station_entry = GetTextEntryToTheRightOfQuery.execute(page_entries, label_station)
        if station_entry is None:
            return texts
        texts.append(station_entry)
        label_min_y = label_nature.bbox[1]
        while station_entry is not None:
            station_entry = GetTextEntryToTheBottomOfQuery.execute(page_entries, station_entry)
            max_y = station_entry.bbox[3]

            if max_y > label_min_y:
                station_entry = None
            else:
                texts.append(station_entry)
        return texts
