import re


class NormalizeSuryaTextQuery:
    @staticmethod
    def execute(text: str) -> str:
        return re.sub(r"</?(?:b|i|u|s)>", "", text, flags=re.IGNORECASE)
