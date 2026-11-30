import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

from series_gallery import select_series_campaign, select_bonus_campaign, is_bonus_day
from strategy import select_slot

class CalendarDatesTests(unittest.TestCase):
    def test_all_46_approved_posts_have_media(self):
        folder = Path(__file__).resolve().parents[1] / "assets" / "series"
        calendar = json.loads((folder / "schedule.json").read_text(encoding="utf-8"))
        self.assertEqual(len(calendar["daily"]), 40)
        self.assertEqual(len(calendar["bonus"]), 5)
        for date, identifier in calendar["daily"].items():
            entry = select_series_campaign(dt.date.fromisoformat(date), folder, folder / "_missing_history.json")
            self.assertIsNotNone(entry, (date, identifier))
            self.assertEqual(entry["id"], identifier)
        for date, identifier in calendar["bonus"].items():
            entry = select_bonus_campaign(dt.date.fromisoformat(date), folder)
            self.assertIsNotNone(entry, (date, identifier))
            self.assertEqual(entry["id"], identifier)

    def test_christmas_and_weekly_reels(self):
        folder = Path(__file__).resolve().parents[1] / "assets" / "series"
        doc = json.loads((folder / "schedule.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["daily"]["2026-12-24"], "day-25")
        self.assertEqual(doc["daily"]["2026-12-25"], "day-26")
        self.assertEqual(doc["daily"]["2026-12-26"], "day-27")
        self.assertEqual([d for d, name in doc["bonus"].items() if name.startswith("extra-week-")],
                         ["2026-12-08", "2026-12-15", "2026-12-22", "2026-12-29"])
        self.assertEqual(doc["bonus"]["2026-12-19"], "extra-photo-10-christmas-family.png")
        self.assertNotIn("2026-12-05", doc["bonus"])  # Day 5 Reel is byte-for-byte the same as Week 1 Reel

    def test_photo_slot_is_early_on_bonus_days(self):
        with tempfile.TemporaryDirectory() as t:
            preference = Path(t) / "performance.json"
            preference.write_text(json.dumps({"adaptive":{"top_slot":20}}))
            self.assertEqual(select_slot(dt.date(2026, 12, 8), preference), 18)
            self.assertTrue(is_bonus_day(dt.date(2026, 12, 8)))
            self.assertFalse(is_bonus_day(dt.date(2026, 12, 9)))

    def test_no_out_of_date_series_fallback(self):
        folder = Path(__file__).resolve().parents[1] / "assets" / "series"
        self.assertIsNone(select_series_campaign(dt.date(2027, 1, 15), folder, folder / "_missing_history.json"))

if __name__ == "__main__":
    unittest.main()
