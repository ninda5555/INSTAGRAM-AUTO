"""Approval gate. An approval is a SHA-256 fingerprint of video + caption + platforms + time.
Any change to any of them voids it. The gate has no config switch."""
import hashlib, json, time
from pathlib import Path
from .config import ROOT

STORE = ROOT / "data" / "approvals.json"


class NotApproved(Exception):
    pass


def fingerprint(video_path, caption, platforms, when_ist):
    h = hashlib.sha256()
    with open(video_path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    h.update(b"\0" + caption.encode())
    h.update(b"\0" + ",".join(sorted(platforms)).encode())
    h.update(b"\0" + when_ist.encode())
    return h.hexdigest()


def _load():
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def record_approval(fp, user_text):
    """Call ONLY with the user's literal reply. Only exact 'approve' counts."""
    if user_text.strip().lower() != "approve":
        raise NotApproved("only the exact reply 'approve' approves a post")
    d = _load()
    d[fp] = {"approved_at": time.time()}
    STORE.parent.mkdir(exist_ok=True)
    STORE.write_text(json.dumps(d))


def require_approval(video_path, caption, platforms, when_ist):
    fp = fingerprint(video_path, caption, platforms, when_ist)
    if fp not in _load():
        raise NotApproved("no approval for this exact video + caption + platforms + time")
    return fp


def approval_card(video, hook, caption, hashtags, platforms, when_ist):
    return (f"APPROVAL NEEDED\nVideo: {video}\nHook: {hook}\nCaption: {caption}\n"
            f"Hashtags: {' '.join(hashtags)}\nPlatforms: {', '.join(platforms)}\n"
            f"When (IST): {when_ist}\nReply: approve / change: ... / skip")
