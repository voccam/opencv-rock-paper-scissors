import unittest

from src.gestures import classify_gesture, is_finger_gap


class TestGestures(unittest.TestCase):
    def test_wrist_notch_is_not_a_finger_gap(self):
        self.assertFalse(is_finger_gap((30, 30), (90, 280), (55, 120),
                                       (20, 20, 100, 270)))

    def test_upright_scissors_gap_is_preserved(self):
        self.assertTrue(is_finger_gap((30, 30), (90, 40), (60, 110),
                                      (20, 20, 100, 270)))

    def test_gap_filter_is_scale_and_translation_invariant(self):
        for scale in (0.5, 1, 2):
            def point(x, y):
                return (x * scale + 15, y * scale + 30)
            bounds = (25 * scale + 15, 20 * scale + 30, 100 * scale, 270 * scale)
            self.assertTrue(is_finger_gap(point(30, 30), point(90, 40),
                                          point(60, 110), bounds))
            self.assertFalse(is_finger_gap(point(30, 30), point(90, 280),
                                           point(55, 120), bounds))

    def test_closed_fist(self):
        self.assertEqual(classify_gesture(0, 0.96), "ROCK")

    def test_compact_fist_with_spurious_notch(self):
        self.assertEqual(classify_gesture(1, 0.94), "ROCK")

    def test_separated_fingers_remain_scissors(self):
        self.assertEqual(classify_gesture(1, 0.72), "SCISSORS")

    def test_multiple_finger_gaps_remain_paper(self):
        for count in (3, 4):
            self.assertEqual(classify_gesture(count, 0.92), "PAPER")

    def test_ambiguous_shape(self):
        self.assertEqual(classify_gesture(2, 0.85), "UNKNOWN")
