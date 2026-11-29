"""Sequence of user-approved ExamBloom photo posts and video reels.

Existing daily schedule is unchanged; only select from this series when the next
numbered asset exists. Incomplete uploads cannot cause missing-media posts.
"""
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
FOLDER = ROOT / "assets" / "series"
HISTORY = ROOT / "data" / "buffer_history.json"

def select_series_campaign(day, root=None, history_file=None):
    folder = Path(root) if root is not None else FOLDER
    history_path = Path(history_file) if history_file is not None else HISTORY
    try:
        config = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        entries = config["campaigns"]
        if not config.get("enabled") or len(entries) < 18:
            return None
        ids = [item["id"] for item in entries]
        if len(set(ids)) != len(ids):
            return None
        history = json.loads(history_path.read_text(encoding="utf-8")) if history_path.exists() else {}
        # On the same day always reuse the item already submitted.
        today_record = history.get(day.isoformat(), {})
        submitted_today = today_record.get("series_id")
        if submitted_today in ids:
            entry = entries[ids.index(submitted_today)]
        else:
            accepted = set()
            for prior_day, record in history.items():
                if prior_day < day.isoformat() and isinstance(record, dict):
                    item_id = record.get("series_id")
                    if item_id in ids and (record.get("instagram") or record.get("tiktok")):
                        accepted.add(item_id)
            entry = next((e for e in entries if e["id"] not in accepted), None)
            if entry is None:
                return None
        name = entry["file"]
        if (not isinstance(name, str) or Path(name).name != name
                or not name.lower().endswith((".jpg", ".jpeg", ".mp4"))):
            return None
        media = folder / name
        if not media.is_file() or media.stat().st_size < 5000:
            return None
        preview = entry.get("preview_file")
        if preview:
            if (not isinstance(preview, str) or Path(preview).name != preview
                    or not preview.lower().endswith((".jpg", ".jpeg"))
                    or not (folder / preview).is_file()):
                return None
        return dict(entry, asset_path=media, folder=folder)
    except (FileNotFoundError, ValueError, KeyError, TypeError, IndexError, OSError):
        return None

def as_series_post(entry, day, destination, url_for):
    from campaign_gallery import as_post
    media_file = entry["asset_path"]
    preview_name = entry.get("preview_file") or media_file.name
    for_image = dict(entry, asset_path=entry["folder"] / preview_name)
    post = as_post(for_image, day, destination, url_for)
    post["series_id"] = entry["id"]
    post["creative_id"] = "series-" + entry["id"]
    if media_file.suffix.lower() == ".mp4":
        post["video_asset"] = str(media_file.relative_to(ROOT))
    return post
