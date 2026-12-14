import json, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULTS = {
    "dry_run": True,
    "max_posts_per_platform_per_hour": 1,
    "max_posts_per_day": 5,
    "bulk_confirm_above": 3,
    "backups_to_keep": 7,
    "timezone": "Asia/Kolkata",
    "max_hashtags": 5,
    "cta": "Free demo ke liye WhatsApp karo: 99031 33664",
    "ai_label": "Voice: AI generated.",
}
# Settings that must never be changeable by config or env. Approval is not a setting.
FORBIDDEN_KEYS = {"auto_approve", "skip_approval", "bypass_approval", "approve_all"}


def load():
    cfg = dict(DEFAULTS)
    p = ROOT / "config.json"
    if p.exists():
        user = json.loads(p.read_text())
        bad = FORBIDDEN_KEYS & set(user)
        if bad:
            raise ValueError(f"config cannot set {sorted(bad)}: approval cannot be bypassed")
        cfg.update(user)
    if os.environ.get("DRY_RUN", "").lower() in ("0", "false", "no"):
        cfg["dry_run"] = False
    return cfg
