"""ExamBloom user-approved campaign media queue.

Discovers images/videos added to assets/series/extra, in addition to the
numbered 17-photo + 1-reel manifest. Posts each media item once, using the
existing once-daily Buffer job; missing media never stops existing posts.
"""
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
FOLDER = ROOT / "assets" / "series"
EXTRA = FOLDER / "extra"
HISTORY = ROOT / "data" / "buffer_history.json"
EXTENSIONS = {".jpg", ".jpeg", ".png", ".mp4"}
MAX_MEDIA_SIZE = 95 * 1024 * 1024

def _valid_media(folder, filename):
    if not isinstance(filename, str) or Path(filename).name != filename:
        return None
    media = folder / filename
    if media.suffix.lower() not in EXTENSIONS or not media.is_file():
        return None
    if not (5000 <= media.stat().st_size <= MAX_MEDIA_SIZE):
        return None
    return media

def _approved_entries(folder):
    entries = []
    data = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if data.get("enabled") is True:
        for entry in data.get("campaigns", []):
            asset = _valid_media(folder, entry.get("file"))
            if asset is None:
                continue
            cover = entry.get("preview_file")
            if cover is not None and _valid_media(folder, cover) is None:
                continue
            entries.append(dict(entry, asset_path=asset, folder=folder))
    extra = folder / "extra"
    if extra.exists():
        try:
            caption_data = json.loads((extra / "captions.json").read_text(encoding="utf-8"))
            if not isinstance(caption_data, dict):
                caption_data = {}
        except (FileNotFoundError, ValueError, OSError):
            caption_data = {}
        for asset in sorted(extra.iterdir(), key=lambda p: p.name.lower()):
            if not asset.is_file() or _valid_media(extra, asset.name) is None:
                continue
            label = re.sub(r"[_-]+", " ", asset.stem).strip()
            label = re.sub(r"^\d+\s+", "", label)[:65].strip()
            if not label:
                label = "Learning together"
            captions = caption_data.get(asset.name, {})
            if not isinstance(captions, dict):
                captions = {}
            headline = captions.get("headline")
            if not (isinstance(headline, list) and len(headline) == 2
                    and all(isinstance(part, str) and part.strip() for part in headline)):
                headline = ["ExamBloom", label]
            entries.append({
                "id": "extra-" + asset.name,
                "file": asset.name,
                "category": captions.get("category", "membership"),
                "headline": headline,
                "detail": captions.get("detail", "Explore a quick learning challenge for your family with ExamBloom."),
                "cta": captions.get("cta", "Try free quizzes and see your child's learning progress at exambloom.co.uk."),
                "hashtags": captions.get("hashtags", "#ExamBloom #FamilyLearning #UKParents #LearningAtHome"),
                "asset_path": asset,
                "folder": extra,
            })
    # Identical filenames in the approved directory represent one post.
    ids = [item["id"] for item in entries]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate campaign IDs")
    return entries

START_DATE = dt.date(2026, 11, 30)

def _dated_calendar(folder):
    path = folder / "schedule.json"
    if not path.is_file():
        return None
    doc = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(doc.get("daily"), dict) or not isinstance(doc.get("bonus"), dict):
        raise ValueError("Invalid social campaign calendar")
    return doc

def is_bonus_day(day, root=None):
    folder = Path(root) if root is not None else FOLDER
    try:
        calendar = _dated_calendar(folder)
        return bool(calendar and calendar["bonus"].get(day.isoformat()))
    except (FileNotFoundError, ValueError, OSError):
        return False

def select_bonus_campaign(day, root=None):
    if day < START_DATE:
        return None
    folder = Path(root) if root is not None else FOLDER
    try:
        calendar = _dated_calendar(folder)
        identifier = calendar["bonus"].get(day.isoformat()) if calendar else None
        if not identifier:
            return None
        return next((entry for entry in _approved_entries(folder)
                     if entry["id"] == identifier), None)
    except (FileNotFoundError, ValueError, KeyError, OSError):
        return None

def select_series_campaign(day, root=None, history_file=None):
    if day < START_DATE:
        return None
    folder = Path(root) if root is not None else FOLDER
    history_path = Path(history_file) if history_file is not None else HISTORY
    try:
        entries = _approved_entries(folder)
        if not entries:
            return None
        ids = {entry["id"] for entry in entries}
        history = json.loads(history_path.read_text(encoding="utf-8")) if history_path.exists() else {}
        record_today = history.get(day.isoformat(), {})
        calendar = _dated_calendar(folder)
        if calendar is not None:
            identifier = calendar["daily"].get(day.isoformat())
            if not identifier:
                return None
            if (record_today.get("instagram") or record_today.get("tiktok")) and record_today.get("series_id") != identifier:
                return None
            return next((entry for entry in entries if entry["id"] == identifier), None)
        # Backwards-compatible sequential selection for older/temporary galleries.
        existing = record_today.get("series_id")
        if existing in ids:
            return next(entry for entry in entries if entry["id"] == existing)
        if record_today.get("instagram") or record_today.get("tiktok"):
            # Do not switch media on a day when an earlier version already sent.
            return None
        sent = set()
        for prior, record in history.items():
            if prior < day.isoformat() and isinstance(record, dict):
                ident = record.get("series_id")
                if ident in ids and (record.get("instagram") or record.get("tiktok")):
                    sent.add(ident)
        return next((entry for entry in entries if entry["id"] not in sent), None)
    except (FileNotFoundError, ValueError, KeyError, TypeError, OSError):
        return None

def as_series_post(entry, day, destination, url_for):
    from campaign_gallery import as_post
    media_file = entry["asset_path"]
    if media_file.suffix.lower() in {".jpg", ".jpeg", ".png"}:
        post = as_post(entry, day, destination, url_for)
    elif entry.get("preview_file"):
        preview = dict(entry, asset_path=entry["folder"] / entry["preview_file"])
        post = as_post(preview, day, destination, url_for)
    else:
        # A video doesn't need a generated/static preview for Buffer publication.
        heading = entry["headline"]
        body = (f"{heading[0]} {heading[1]}\n\n{entry['detail']}\n\n"
                f"{entry['cta']}\n\n{entry['hashtags']}")
        post = {
            "date": day.isoformat(), "category": entry.get("category", "membership"),
            "headline": heading, "detail": entry["detail"],
            "helper": "Learning together",
            "facebook_caption": body, "instagram_caption": body,
            "site": "https://exambloom.co.uk",
        }
    post["series_id"] = entry["id"]
    post["creative_id"] = "series-" + entry["id"]
    if media_file.suffix.lower() == ".mp4":
        post["video_asset"] = str(media_file.relative_to(ROOT))
    return post
