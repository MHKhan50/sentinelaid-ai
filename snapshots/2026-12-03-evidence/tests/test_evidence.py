import unittest
from evidence import assess_record

class EvidenceTests(unittest.TestCase):
    def test_complete_metadata(self):
        result = assess_record({
            "publisher": "Example Relief Agency",
            "published_date": "2026-12-03",
            "url": "https://example.org/report",
            "author": "Research Team",
            "summary": "Public humanitarian needs assessment."
        })
        self.assertEqual(result["metadata_score"], 100)
        self.assertFalse(result["review_required"])

    def test_missing_and_invalid_metadata_flagged(self):
        result = assess_record({"publisher": "Org", "published_date": "yesterday",
                                "url": "not-a-url", "author": "", "summary": ""})
        self.assertTrue(result["review_required"])
        self.assertIn("summary", result["missing_fields"])
        self.assertFalse(result["checks"]["url_format_valid"])

if __name__ == "__main__":
    unittest.main()
