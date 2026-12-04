import unittest
from gap_analysis import analyze_gaps

class GapAnalysisTests(unittest.TestCase):
    def test_gap_and_sorting(self):
        result = analyze_gaps([
            {"category": "Water", "people_in_need": 100, "people_reached": 60},
            {"category": "Shelter", "people_in_need": 200, "people_reached": 50},
        ])
        self.assertEqual(result[0]["category"], "Shelter")
        self.assertEqual(result[0]["estimated_gap"], 150)
        self.assertEqual(result[1]["gap_percent"], 40.0)

    def test_reached_cannot_exceed_need(self):
        with self.assertRaises(ValueError):
            analyze_gaps([{"category": "Food", "people_in_need": 10, "people_reached": 11}])

    def test_negative_counts_rejected(self):
        with self.assertRaises(ValueError):
            analyze_gaps([{"category": "Water", "people_in_need": -1, "people_reached": 0}])

if __name__ == "__main__":
    unittest.main()
