import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

import features.ocr.queries.GetPageEntriesForPdfFileViaDatalabQuery as datalab
from features.ocr.queries.GetPageEntriesForPdfFileViaDatalabQuery import (
    GetPageEntriesForPdfFileViaDatalabQuery,
    _cluster_rows,
    _parse_word_bbox_html,
    _sort_words_left_to_right,
    _split_line_by_gaps,
)
from utils.CustomEncoder import CustomEncoder

FIXTURE = Path(__file__).parent / "fixtures" / "datalab_wordbbox_tuv.html"
OUTPUT_DIR = Path(__file__).parent / "output"


def _word(text, x1, x2, y1=100, y2=120, conf=1.0):
    return {"text": text, "bbox": [x1, y1, x2, y2], "conf": conf}


def _texts(groups):
    return [" ".join(w["text"] for w in g) for g in groups]


class GetPageEntriesForPdfFileViaDatalabQueryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = FIXTURE.read_text()

    def setUp(self):
        # Pin the gap/row factors so tests don't depend on the developer's .env.
        self._orig_gap = datalab._GAP_FACTOR
        self._orig_row = datalab._ROW_FACTOR
        datalab._GAP_FACTOR = 1.0
        datalab._ROW_FACTOR = 0.5

    def tearDown(self):
        datalab._GAP_FACTOR = self._orig_gap
        datalab._ROW_FACTOR = self._orig_row

    # --- _split_line_by_gaps (pure, synthetic) ---
    def test_single_word_not_split(self):
        self.assertEqual(len(_split_line_by_gaps([_word("Hello", 10, 80)])), 1)

    def test_normal_phrase_not_split(self):
        words = [_word("Amtliches", 10, 90), _word("Kennzeichen", 92, 180),
                 _word("number:", 185, 250)]
        groups = _split_line_by_gaps(words)
        self.assertEqual(_texts(groups), ["Amtliches Kennzeichen number:"])

    def test_tab_gap_splits_into_two_cells(self):
        words = [_word("Amtliches", 10, 90), _word("Kennzeichen", 92, 180),
                 _word("Fahrgestellnummer", 450, 600), _word("Vehicle", 605, 670)]
        self.assertEqual(
            _texts(_split_line_by_gaps(words)),
            ["Amtliches Kennzeichen", "Fahrgestellnummer Vehicle"],
        )

    def test_three_columns_split(self):
        words = [_word("A", 10, 40), _word("B", 300, 330), _word("C", 600, 630)]
        self.assertEqual(_texts(_split_line_by_gaps(words)), ["A", "B", "C"])

    def test_unsorted_input_is_ordered_by_x(self):
        words = [_word("Vehicle", 605, 670), _word("Amtliches", 10, 90)]
        # far apart -> two cells, ordered left-to-right
        self.assertEqual(_texts(_split_line_by_gaps(words)), ["Amtliches", "Vehicle"])

    # --- _sort_words_left_to_right (pure, synthetic) ---
    def test_corrupt_x1_bbox_reordered_by_x2(self):
        # Reproduces the TÜV case: "TÜV" has a corrupt x1 (226) that puts it
        # before "Ausstellende", but its x2 (647) correctly places it after
        # "authority:" and before "SÜD".
        words = [
            _word("1.", 164, 180),
            _word("Ausstellende", 228, 328),
            _word("Behörde", 331, 402),
            _word("/", 405, 411),
            _word("Issuing", 414, 470),
            _word("authority:", 477, 549),
            _word("TÜV", 226, 647),   # corrupt x1
            _word("SÜD", 654, 689),
            _word("Industrie", 695, 764),
        ]
        ordered = _sort_words_left_to_right(words)
        texts = [w["text"] for w in ordered]
        tuv_idx = texts.index("TÜV")
        self.assertGreater(tuv_idx, texts.index("authority:"))
        self.assertLess(tuv_idx, texts.index("SÜD"))

    def test_corrupt_bbox_shares_x1_with_successor(self):
        # Variant of the TÜV case where the corrupt wide box shares x1 (229)
        # exactly with the word it should follow. The x2 tie-break must still
        # place the narrow "Ausstellende" first so TÜV can be reordered.
        words = [
            _word("Ausstellende", 229, 330),
            _word("Behörde", 333, 402),
            _word("authority:", 480, 549),
            _word("TÜV", 229, 651),   # corrupt x1, equal to Ausstellende
            _word("SÜD", 654, 692),
        ]
        ordered = _sort_words_left_to_right(words)
        texts = [w["text"] for w in ordered]
        self.assertEqual(texts[0], "Ausstellende")
        self.assertGreater(texts.index("TÜV"), texts.index("authority:"))
        self.assertLess(texts.index("TÜV"), texts.index("SÜD"))

    def test_colon_with_shared_x2_not_reordered(self):
        # ":" shares x2 with "number" (both 1216) and has x1 inside it, but
        # its x2 is not greater than the next word's x2 ("WSM..." x2=1422),
        # so it must NOT be reordered — it should stay after "number".
        words = [
            _word("identification", 1046, 1147),
            _word("number", 1153, 1216),
            _word(":", 1209, 1216),
            _word("WSM000003SV018983", 1233, 1422),
        ]
        ordered = _sort_words_left_to_right(words)
        texts = [w["text"] for w in ordered]
        self.assertLess(texts.index("number"), texts.index(":"))

    def test_corrupt_bbox_does_not_cause_spurious_split(self):
        # The same TÜV words must not be split into two columns: without the
        # overlap fix, TÜV's wide bbox makes the authority:/SÜD gap look large.
        words = [
            _word("1.", 164, 180),
            _word("Ausstellende", 228, 328),
            _word("Behörde", 331, 402),
            _word("/", 405, 411),
            _word("Issuing", 414, 470),
            _word("authority:", 477, 549),
            _word("TÜV", 226, 647),   # corrupt x1
            _word("SÜD", 654, 689),
            _word("Industrie", 695, 764),
        ]
        groups = _split_line_by_gaps(words)
        all_texts = {w["text"] for g in groups for w in g}
        tuv_group = next(g for g in groups if any(w["text"] == "TÜV" for w in g))
        sud_group = next(g for g in groups if any(w["text"] == "SÜD" for w in g))
        self.assertIs(tuv_group, sud_group, "TÜV and SÜD must be in the same column")

    # --- _cluster_rows (pure, synthetic) ---
    def test_single_row_not_clustered(self):
        words = [_word("A", 10, 40), _word("B", 50, 80), _word("C", 90, 120)]
        self.assertEqual(len(_cluster_rows(words)), 1)

    def test_stacked_rows_separated(self):
        # German row (y 100-120) and English row directly below (y 124-144),
        # passed interleaved as Datalab emits them within one block.
        german = [_word("Die", 228, 253), _word("Nummer", 258, 347)]
        english = [_word("The", 228, 256, y1=124, y2=144),
                   _word("number", 258, 350, y1=124, y2=144)]
        rows = _cluster_rows([german[0], english[0], german[1], english[1]])
        self.assertEqual(len(rows), 2)
        row_texts = [{w["text"] for w in r} for r in rows]
        self.assertIn({"Die", "Nummer"}, row_texts)
        self.assertIn({"The", "number"}, row_texts)

    # --- _parse_word_bbox_html (real fixture, no network) ---
    def test_fixture_bilingual_line_not_interleaved(self):
        pages = _parse_word_bbox_html(self.html)
        texts = [e.original_text for e in pages[0].page_entries]
        self.assertIn("7.2.3. Die Nummer(n) der Prüfberichte /", texts)
        self.assertIn("The number(s) of the report(s):", texts)
        # The stacked German/English rows must not be interleaved into one
        # entry (the original bug produced "... Nummer(n) number(s) ...").
        for t in texts:
            self.assertFalse("Nummer(n)" in t and "number(s)" in t,
                             f"stacked rows interleaved in: {t!r}")

    def test_fixture_parses_one_page_with_many_lines(self):
        pages = _parse_word_bbox_html(self.html)
        self.assertEqual(len(pages), 1)
        self.assertGreater(len(pages[0].page_entries), 100)
        self.assertEqual(pages[0].page_number, 0)

    def test_fixture_tab_row_is_split(self):
        pages = _parse_word_bbox_html(self.html)
        texts = [e.original_text for e in pages[0].page_entries]
        kennzeichen = [t for t in texts if "Amtliches Kennzeichen" in t]
        fahrgestell = [t for t in texts if t.startswith("Fahrgestellnummer")]
        self.assertEqual(len(kennzeichen), 1)
        self.assertEqual(len(fahrgestell), 1)
        # The two cells must be distinct entries, not one merged line.
        self.assertNotIn("Fahrgestellnummer", kennzeichen[0])

    def test_fixture_table_cells_are_separate_entries(self):
        pages = _parse_word_bbox_html(self.html)
        texts = [e.original_text for e in pages[0].page_entries]
        self.assertIn("Wärmedämmung", texts)
        self.assertIn("Insulated", texts)

    def test_entries_have_valid_bbox_and_confidence(self):
        pages = _parse_word_bbox_html(self.html)
        for e in pages[0].page_entries:
            x1, y1, x2, y2 = e.bbox
            self.assertLess(x1, x2)
            self.assertLess(y1, y2)
            self.assertGreaterEqual(e.confidence, 0.0)
            self.assertLessEqual(e.confidence, 1.0)

    def test_fixture_wrapped_stamp_not_interleaved(self):
        # The footer stamp "TÜV SÜD Industrie Service" wraps with "GmbH" on a
        # second line, inside a multi-column block. It must not interleave into
        # "TÜV GmbH SÜD ..." (columns must be isolated before row clustering).
        pages = _parse_word_bbox_html(self.html)
        for e in pages[0].page_entries:
            self.assertNotIn("GmbH SÜD", e.original_text)
            self.assertNotIn("TÜV GmbH", e.original_text)

    # --- dump parsed pages to JSON for inspection ---
    def test_dump_pages_json(self):
        pages = _parse_word_bbox_html(self.html)
        print("\n")
        print(
            json.dumps([p.to_dict() for p in pages], cls=CustomEncoder,
                       ensure_ascii=False, indent=2)
        )

    # --- execute() wired offline (mock the network) ---
    def test_execute_uses_html_without_network(self):
        os.environ["DATALAB_API_KEY"] = "test-key"
        fake_result = {"success": True, "status": "complete", "html": self.html}
        with patch.object(GetPageEntriesForPdfFileViaDatalabQuery, "_convert",
                          return_value=fake_result) as mocked:
            pages = GetPageEntriesForPdfFileViaDatalabQuery.execute("ignored.pdf")
        mocked.assert_called_once()
        self.assertEqual(len(pages), 1)
        self.assertGreater(len(pages[0].page_entries), 100)


if __name__ == "__main__":
    unittest.main()
