import unittest

from demo import example
from evidence import Citation, validate_evidence
from windowing import split_windows


def plan(rows, duration=3000, limit=2):
    return split_windows(rows, max_duration_ms=duration, max_utterances=limit,
                         context_before_ms=400, context_after_ms=400)


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.rows, self.windows = example()
        self.answer = Citation("u3", "可以", "A")

    def test_context_overlaps_but_ownership_partitions(self):
        first, second = self.windows
        self.assertEqual((first["context_end_idx"], second["context_start_idx"]), (3, 1))
        self.assertEqual((first["owned_end_idx"], second["owned_start_idx"]), (2, 2))
        with self.assertRaisesRegex(ValueError, "outside"):
            validate_evidence(self.rows, self.windows, [[self.answer], []])

    def test_duplicate_quote_is_retained_once(self):
        repeated = Citation("u3", "可 以", "A")
        result = validate_evidence(self.rows, self.windows, [[], [self.answer, repeated]])
        self.assertEqual(result, [self.answer])

    def test_wrong_quote_or_speaker_is_rejected(self):
        for quote, speaker in [("不行", "A"), ("可以", "B"), ("  ", "A")]:
            with self.subTest(quote=quote, speaker=speaker), self.assertRaises(ValueError):
                validate_evidence(self.rows, self.windows, [[], [Citation("u3", quote, speaker)]])

    def test_missing_result_and_incomplete_partition_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_evidence(self.rows, self.windows, [[]])
        with self.assertRaises(ValueError):
            validate_evidence(self.rows, self.windows[:1], [[]])

    def test_single_oversized_utterance_is_kept_intact(self):
        windows = plan(self.rows, duration=100)
        self.assertEqual([w["owned_start_idx"] for w in windows], [0, 1, 2, 3])

    def test_empty_and_invalid_inputs(self):
        self.assertEqual(plan([]), [])
        with self.assertRaises(ValueError):
            plan(self.rows, limit=0)
        with self.assertRaises(ValueError):
            plan(self.rows[::-1])
        with self.assertRaises(ValueError):
            plan([self.rows[0], self.rows[0]])
