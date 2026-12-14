import json, re, shutil, subprocess, time
from pathlib import Path
from .config import ROOT, load

SPECS = {  # platform: (max_seconds, max_mb, aspect w/h)
    "instagram": (90, 300, 9 / 16),
    "facebook": (90, 1024, 9 / 16),
}


COMPETITORS = ("petpooja", "syspedia", "thenoqueue", "tablino", "aisensy", "wati", "intellibook", "interakt", "mybillbook",
               "vyapar", "khatabook", "zylu", "zoho bookings", "gohighlevel", "digital rosogulla", "marko & brando",
               "digital spice up", "chowdhury international", "zomato", "swiggy")


class RuleViolation(Exception):
    pass


def check_caption(caption, hashtags, cfg=None):
    cfg = cfg or load()
    if re.search(r"[ऀ-ॿ]", caption):
        raise RuleViolation("Devanagari in caption: use Roman Hinglish")
    if len(hashtags) > cfg["max_hashtags"]:
        raise RuleViolation(f"max {cfg['max_hashtags']} hashtags")
    if not caption.strip().endswith(cfg["cta"]) and cfg["cta"] not in caption:
        raise RuleViolation("caption must contain the standard CTA")
    low = caption.lower()
    if re.search(r"(rs\.?|₹|inr)\s*\d|\d+\s*x\b|\bdiscount\b|\boffer\b", low):
        raise RuleViolation("no prices, offers or 10x claims")
    if "knocklane" in low and "coming soon" not in low:
        raise RuleViolation("Knocklane must be marked 'Coming soon'")
    if re.search(r"sabse sasta|cheapest|free trial|guarantee|already used by|trusted by|doubl(e|ing) (your|the) |zero no-?shows?", low):
        raise RuleViolation("unsafe claim (price/trial/guarantee/social-proof): ask the owner first")
    if "knocklane" in low and re.search(r"\blive\b", low):
        raise RuleViolation("Knocklane is not live: say Coming soon")
    for name in COMPETITORS:
        if re.search(rf"\b{name}\b", low):
            raise RuleViolation(f"never name competitors ({name})")
    for name in ("dui kanya", "the lay lawn"):
        if name in low:
            raise RuleViolation("client names need written permission")


def probe(video):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height:format=duration,size", "-of", "json", str(video)])
    j = json.loads(out)
    s, f = j["streams"][0], j["format"]
    return int(s["width"]), int(s["height"]), float(f["duration"]), int(f["size"])


def check_video_specs(video, platforms):
    w, h, dur, size = probe(video)
    for p in platforms:
        max_s, max_mb, aspect = SPECS[p]
        if dur > max_s: raise RuleViolation(f"{p}: {dur:.0f}s exceeds {max_s}s")
        if size > max_mb * 1e6: raise RuleViolation(f"{p}: file too large")
        if abs(w / h - aspect) > 0.01: raise RuleViolation(f"{p}: must be 9:16, got {w}x{h}")


LOG = ROOT / "data" / "post_log.json"


def check_limits(platform, n_videos=1, bulk_confirmed=False, now=None, cfg=None):
    cfg = cfg or load()
    now = now or time.time()
    if n_videos > cfg["bulk_confirm_above"] and not bulk_confirmed:
        raise RuleViolation(f"more than {cfg['bulk_confirm_above']} videos needs a second confirmation")
    log = json.loads(LOG.read_text()) if LOG.exists() else []
    if sum(1 for e in log if e["platform"] == platform and now - e["t"] < 3600) >= cfg["max_posts_per_platform_per_hour"]:
        raise RuleViolation(f"{platform}: max posts per hour reached")
    if sum(1 for e in log if now - e["t"] < 86400) >= cfg["max_posts_per_day"]:
        raise RuleViolation("max posts per day reached")


def log_post(platform, ref, now=None):
    log = json.loads(LOG.read_text()) if LOG.exists() else []
    log.append({"platform": platform, "ref": ref, "t": now or time.time()})
    LOG.parent.mkdir(exist_ok=True)
    LOG.write_text(json.dumps(log))


def backup(keep=None):
    keep = keep or load()["backups_to_keep"]
    dest_root = ROOT / "backups"
    dest = dest_root / time.strftime("%Y%m%d-%H%M%S")
    dest.mkdir(parents=True)
    for d in ("data", "output"):
        if (ROOT / d).exists():
            shutil.copytree(ROOT / d, dest / d)
    for old in sorted(dest_root.iterdir())[:-keep]:
        shutil.rmtree(old)
    return dest


def redact(text):
    return re.sub(r"EAA[A-Za-z0-9]{10,}", "[REDACTED]", text)
