from features.atp_parser.exceptions.InvalidCertificateFileException import InvalidCertificateFileException
from features.ocr.dtos.PageEntry import PageEntry

from features.atp_parser.dtos.Certificate import Certificate
from features.ocr.dtos.TextEntry import TextEntry


class GetLevenshteinDistanceQuery:
    @staticmethod
    def execute(original_text: str, text_to_find: str) -> float:
        # Compute Levenshtein distance
        len1, len2 = len(original_text), len(text_to_find)
        levenshtein_matrix = [[0] * (len2 + 1) for _ in range(len1 + 1)]

        for i in range(len1 + 1):
            levenshtein_matrix[i][0] = i
        for j in range(len2 + 1):
            levenshtein_matrix[0][j] = j

        for i in range(1, len1 + 1):
            for j in range(1, len2 + 1):
                cost = 0 if original_text[i - 1] == text_to_find[j - 1] else 1
                levenshtein_matrix[i][j] = min(
                    levenshtein_matrix[i - 1][j] + 1,  # deletion
                    levenshtein_matrix[i][j - 1] + 1,  # insertion
                    levenshtein_matrix[i - 1][j - 1] + cost  # substitution
                )

        levenshtein_distance = levenshtein_matrix[len1][len2]
        return levenshtein_distance
