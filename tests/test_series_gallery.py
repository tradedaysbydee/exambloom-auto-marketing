import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

from series_gallery import select_series_campaign, as_series_post
from bot import url_for, SITE


class SeriesGalleryTests(unittest.TestCase):
    def make_folder(self, root):
        folder = Path(root)
        (folder / "manifest.json").write_text(json.dumps({"enabled": True, "campaigns": [
            {"id": "first", "file": "day-01.jpg", "category": "membership",
             "headline": ["Learning", "together"], "detail": "Family quiz",
             "cta": "Visit ExamBloom", "hashtags": "#ExamBloom"},
            {"id": "reel", "file": "day-02.mp4", "category": "membership",
             "headline": ["Family", "Reel"], "detail": "Watch a family quiz",
             "cta": "Visit ExamBloom", "hashtags": "#ExamBloom"}
        ]}))
        (folder / "day-01.jpg").write_bytes(b"x" * 6000)
        (folder / "day-02.mp4").write_bytes(b"x" * 6000)
        return folder

    def test_selects_sequential_photo_and_reel(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.make_folder(tmp)
            history = folder / "history.json"
            first = select_series_campaign(dt.date(2026, 12, 1), folder, history)
            self.assertEqual(first["id"], "first")
            history.write_text(json.dumps({
                "2026-12-01": {"series_id": "first", "instagram": {"post_id": "123"}}
            }))
            second = select_series_campaign(dt.date(2026, 12, 2), folder, history)
            self.assertEqual(second["id"], "reel")
            p = as_series_post(second, dt.date(2026, 12, 2), SITE, url_for)
            self.assertEqual(p["series_id"], "reel")
            self.assertTrue(p["video_asset"].endswith("day-02.mp4"))

    def test_additional_files_are_autodiscovered_and_no_repeat(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.make_folder(tmp)
            extra = folder / "extra"
            extra.mkdir()
            (extra / "additional-photo.png").write_bytes(b"x" * 6000)
            history = folder / "history.json"
            history.write_text(json.dumps({
                "2026-12-01": {"series_id": "first", "instagram": {"post_id": "1"}},
                "2026-12-02": {"series_id": "reel", "instagram": {"post_id": "2"}}
            }))
            item = select_series_campaign(dt.date(2026, 12, 3), folder, history)
            self.assertEqual(item["id"], "extra-additional-photo.png")

    def test_partial_upload_does_not_block_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.make_folder(tmp)
            (folder / "day-01.jpg").unlink()
            (folder / "day-02.mp4").unlink()
            self.assertIsNone(select_series_campaign(dt.date(2026, 12, 1), folder, folder / "history.json"))

if __name__ == "__main__":
    unittest.main()
