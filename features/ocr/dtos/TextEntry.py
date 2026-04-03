from features.ocr.queries.NormalizeSuryaTextQuery import NormalizeSuryaTextQuery


class TextEntry:
    def __init__(self, text: str, confidence: float, bbox: list):
        self.original_text = text
        self.text = NormalizeSuryaTextQuery.execute(text)
        self.confidence = confidence
        self.bbox = bbox

    def to_dict(self) -> dict:
        return {
            "original_text": self.original_text,
            "text": self.text,
            "confidence": self.confidence,
            "bbox": self.bbox
        }
