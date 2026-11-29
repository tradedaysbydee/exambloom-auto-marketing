import unittest
from buffer_publish import build_input

class BufferMediaTests(unittest.TestCase):
    def test_image_remains_regular_instagram_post(self):
        payload = build_input({"id": "i", "service": "instagram"}, "https://example.com/a.jpg",
                              {"instagram_caption": "caption", "headline": ["a", "b"], "detail": "x"})
        self.assertEqual(payload["metadata"]["instagram"]["type"], "post")
        self.assertIn("image", payload["assets"][0])

    def test_video_goes_out_as_reel(self):
        payload = build_input({"id": "i", "service": "instagram"}, "https://example.com/a.jpg",
                              {"instagram_caption": "caption", "headline": ["a", "b"], "detail": "x"},
                              "https://example.com/reel.mp4")
        self.assertEqual(payload["metadata"]["instagram"]["type"], "reel")
        self.assertEqual(payload["assets"][0]["video"]["url"], "https://example.com/reel.mp4")

    def test_tiktok_video_asset(self):
        payload = build_input({"id": "t", "service": "tiktok"}, "https://example.com/a.jpg",
                              {"instagram_caption": "caption", "headline": ["Family quiz", "Time"], "detail": "x"},
                              "https://example.com/reel.mp4")
        self.assertIn("video", payload["assets"][0])

if __name__ == "__main__":
    unittest.main()
