class GetLevenshteinDistanceForPrefixQuery:
    @staticmethod
    def execute(original_text: str, prefix_to_find: str) -> float:
        # Compute Levenshtein distance
        len1, len2 = len(original_text), len(prefix_to_find)
        levenshtein_matrix = [[0] * (len2 + 1) for _ in range(len1 + 1)]

        for i in range(len1 + 1):
            levenshtein_matrix[i][0] = i
        for j in range(len2 + 1):
            levenshtein_matrix[0][j] = j

        for i in range(1, len1 + 1):
            for j in range(1, len2 + 1):
                cost = 0 if original_text[i - 1] == prefix_to_find[j - 1] else 1
                levenshtein_matrix[i][j] = min(
                    levenshtein_matrix[i - 1][j] + 1,  # deletion
                    levenshtein_matrix[i][j - 1] + 1,  # insertion
                    levenshtein_matrix[i - 1][j - 1] + cost  # substitution
                )
        min_cost = levenshtein_matrix[len1][len2]
        for i in range(1, len1 + 1):
            min_cost = min(min_cost, levenshtein_matrix[i][len2])
        return min_cost
