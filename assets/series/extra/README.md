# Additional ExamBloom photos and Reels

Upload your **extra approved** social media designs here to have the existing
daily ExamBloom marketing bot recognize them automatically.

- Supported formats: `.jpg`, `.jpeg`, `.png`, and `.mp4`
- Give each file a descriptive unique name; avoid repeating the same design
- Use Instagram-friendly vertical layouts and legible questions
- Pictures are fitted onto a 1080x1350 canvas without cropping
- MP4 videos are sent as an Instagram Reel and TikTok video when supported
- A descriptive filename becomes the generic caption heading
- Already accepted items are recorded in `data/buffer_history.json` so they aren't repeatedly sent
- Files here use the existing daily scheduled posting opportunity; uploading does not send an immediate post
- Publishing depends on GitHub Actions running and valid Buffer accounts/permissions

**Do not** put extra files directly into `assets/campaigns`: that gallery uses a
separate fixed image manifest. New files should go inside this `extra` folder.

The Day 1–17 image/video series uses the parent `assets/series` folder. When its
files are present, those are prioritized before these extras.
