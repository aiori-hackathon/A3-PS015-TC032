
"""Focused tests for the network health score."""

import unittest

from src.health_score import calculate_health_score


class CalculateHealthScoreTests(unittest.TestCase):

    def test_missing_measurement_is_unavailable(self):
        result = calculate_health_score(20, 5, None)

        self.assertFalse(result["ready"])
        self.assertIsNone(result["score"])
        self.assertEqual(result["grade"], "Unavailable")

    def test_negative_measurement_is_unavailable(self):
        result = calculate_health_score(20, -1, 0)

        self.assertFalse(result["ready"])
        self.assertEqual(result["grade"], "Unavailable")

    def test_low_packet_loss_keeps_weighted_score(self):
        result = calculate_health_score(20, 5, 2)

        self.assertTrue(result["ready"])
        self.assertEqual(result["score"], 87)
        self.assertEqual(result["grade"], "Good")

    def test_packet_loss_at_warning_threshold_caps_score_to_poor(self):
        result = calculate_health_score(0, 0, 10)

        self.assertEqual(result["score"], 49)
        self.assertEqual(result["grade"], "Poor")
        self.assertIn("10%", result["message"])

    def test_packet_loss_above_warning_threshold_stays_poor(self):
        result = calculate_health_score(10, 2, 25)

        self.assertEqual(result["score"], 49)
        self.assertEqual(result["grade"], "Poor")

    def test_loss_below_warning_threshold_is_not_capped(self):
        result = calculate_health_score(0, 0, 9.9)

        self.assertEqual(result["score"], 70)
        self.assertEqual(result["grade"], "Fair")


if __name__ == "__main__":
    unittest.main()
