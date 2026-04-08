class ParseKCoefficientFromTextQuery:
    @staticmethod
    def execute(text: str) -> str:
        coefficient = text
        if ' ' in coefficient:
            coefficient = coefficient.split(' ')[0].strip()
        coefficient = coefficient.replace(',', '.')
        return coefficient
