# ExamBloom automated Day 1–17 and new social content queue

The connected GitHub Actions job retains its existing once-per-day UK posting
schedule and uses Buffer to send approved photo posts or MP4 videos.

## Original Day 1–17 content

Upload the **17 prepared JPGs** and the **10-second MP4 video** from the
ChatGPT Day 1–17 ZIP to this folder, `assets/series/`, using GitHub
**Add file → Upload files**. Each original filename is listed in
`manifest.json`. Day 5 includes **one JPG post and one separate Reel**.

The bot chooses the **first available, not-yet-accepted** item in manifest
order. If an image is absent it is skipped safely. Upload the whole set together
to preserve intended order.

## Extra user-submitted photos and Reels

Upload further approved JPG, JPEG, PNG or MP4 files into
[`extra/`](extra/). The bot automatically detects supported files, posting
them **after** the original numbered content whenever original files are
available. Unique descriptive filenames are used to compose simple captions.
No changes to the manifest or posting code are needed.

Photos are fitted inside a 1080×1350 post without cropping quiz text;
MP4 files are submitted to Instagram as Reels and to TikTok as videos.

## Safety and publishing confirmation

- A file is **not** published immediately when committed; it is selected at
  the next regular scheduled opportunity
- The queue falls back to the existing image/quiz rotation when no new media
  is present; the scheduled GitHub Actions workflow is unchanged
- Post acceptance is recorded in `data/buffer_history.json` to avoid repeats
- Connected Buffer channels and valid publishing permissions are still required
- A successful workflow or Buffer API acceptance does **not** guarantee a
  public social post; check the Instagram/TikTok profile and Buffer's sent
  statuses
- Keep individual videos under GitHub's 100 MB file limit; vertical 9:16
  H.264 MP4 is recommended

Do not upload the ZIP archive as one file. Extract it first, then upload the
individual JPG and MP4 assets into the correct folders.
