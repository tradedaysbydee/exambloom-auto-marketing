"""One-off sequence for user-approved ExamBloom Day 1–17 photo and video posts.

Uses one existing once-daily Buffer run, falling back to the prior gallery until
all uploaded media are present. Progress comes from accepted Buffer history,
not wall-clock calendar dates, so a late upload still starts with Day 1.
"""
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
FOLDER = ROOT / "assets" / "series"
HISTORY = ROOT / "data" / "buffer_history.json"
PREFIX = "day-"


def select_series_campaign(day, root=None, history_file=None):
    folder = Path(root) if root is not None else FOLDER
    history_path = Path(history_file) if history_file is not None else HISTORY
    try:
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        entries = manifest["campaigns"]
        if manifest.get("enabled") is not True or len(entries) != 18:
            return None
        ids = [entry["id"] for entry in entries]
        if len(set(ids)) != len(ids):
            return None
        for entry in entries:
            name = entry["file"]
            if (not isinstance(name, str) or Path(name).name != name
                    or not name.lower().endswith((".jpg", ".jpeg", ".mp4"))
                    or not (folder / name).is_file()):
                return None
            preview = entry.get("preview_file")
            if preview and (not isinstance(preview, str)
                            or Path(preview).name != preview
                            or not preview.lower().endswith((".jpg", ".jpeg"))
                            or not (folder / preview).is_file()):
                return None
        history = json.loads(history_path.read_text(encoding="utf-8")) if history_path.exists() else {}
        # If this day's image was already submitted, never select a different
        # one on a later GitHub schedule window that same day.
        today_record = history.get(day.isoformat(), {})
        existing_id = today_record.get("series_id")
        if existing_id in ids:
            return dict(entries[ids.index(existing_id)], asset_path=folder / entries[ids.index(existing_id)]["file"], folder=folder)
        accepted_ids = set()
        for key, record in history.items():
            if key < day.isoformat() and isinstance(record, dict):
                series_id = record.get("series_id")
                if series_id in ids and (record.get("instagram") or record.get("tiktok")):
                    accepted_ids.add(series_id)
        if len(accepted_ids) >= len(entries):
            return None
        # Ordinal sequence; if a date was missed or media was uploaded late,
        # resume at the next unposted item rather than skipping several days.
        entry = next((e for e in entries if e["id"] not in accepted_ids), None)
        if entry is None:
            return None
        return dict(entry, asset_path=folder / entry["file"], folder=folder)
    except (FileNotFoundError, ValueError, KeyError, TypeError, IndexError, OSError):
        return None


def as_series_post(entry, day, destination, url_for):
    from campaign_gallery import as_post
    media_file = entry["asset_path"]
    image_file = entry.get("preview_file") or media_file.name
    for_image = dict(entry, asset_path=entry["folder"] / image_file)
    post = as_post(for_image, day, destination, url_for)
    post["series_id"] = entry["id"]
    post["creative_id"] = "series-" + entry["id"]
    if media_file.suffix.lower() == ".mp4":
        post["video_asset"] = str(media_file.relative_to(ROOT))
    post["category"] = entry.get("category", "membership")
    return post
