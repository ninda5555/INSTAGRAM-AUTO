import json, os, subprocess, tempfile, time, unittest
from pathlib import Path
from socialagent import approval, safety, config
from socialagent.safety import RuleViolation

CTA = "Free demo ke liye WhatsApp karo: 99031 33664"


def make_video(path, w=1080, h=1920, secs=2):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    f"color=c=black:s={w}x{h}:d={secs}", "-pix_fmt", "yuv420p", str(path)], check=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        approval.STORE = self.tmp / "approvals.json"
        safety.LOG = self.tmp / "log.json"
        self.v = self.tmp / "v.mp4"
        make_video(self.v)


class TestApproval(Base):
    def test_unapproved_blocked(self):
        with self.assertRaises(approval.NotApproved):
            approval.require_approval(self.v, "cap", ["instagram"], "t1")

    def test_exact_approve_passes(self):
        fp = approval.fingerprint(self.v, "cap", ["instagram"], "t1")
        approval.record_approval(fp, "approve")
        approval.require_approval(self.v, "cap", ["instagram"], "t1")

    def test_loose_words_do_not_approve(self):
        fp = approval.fingerprint(self.v, "cap", ["instagram"], "t1")
        for txt in ("ok", "yes", "approved maybe", "skip", "change: x", ""):
            with self.assertRaises(approval.NotApproved):
                approval.record_approval(fp, txt)

    def test_caption_change_voids(self):
        approval.record_approval(approval.fingerprint(self.v, "cap", ["instagram"], "t1"), "approve")
        with self.assertRaises(approval.NotApproved):
            approval.require_approval(self.v, "cap2", ["instagram"], "t1")

    def test_platform_change_voids(self):
        approval.record_approval(approval.fingerprint(self.v, "cap", ["instagram"], "t1"), "approve")
        with self.assertRaises(approval.NotApproved):
            approval.require_approval(self.v, "cap", ["instagram", "facebook"], "t1")

    def test_time_change_voids(self):
        approval.record_approval(approval.fingerprint(self.v, "cap", ["instagram"], "t1"), "approve")
        with self.assertRaises(approval.NotApproved):
            approval.require_approval(self.v, "cap", ["instagram"], "t2")

    def test_video_change_voids(self):
        approval.record_approval(approval.fingerprint(self.v, "cap", ["instagram"], "t1"), "approve")
        make_video(self.v, secs=3)
        with self.assertRaises(approval.NotApproved):
            approval.require_approval(self.v, "cap", ["instagram"], "t1")

    def test_platform_order_irrelevant(self):
        a = approval.fingerprint(self.v, "c", ["instagram", "facebook"], "t")
        b = approval.fingerprint(self.v, "c", ["facebook", "instagram"], "t")
        self.assertEqual(a, b)

    def test_card_has_all_fields(self):
        c = approval.approval_card("v.mp4", "HOOK", "CAP", ["#a"], ["instagram"], "15 Dec 8:30 PM")
        for s in ("v.mp4", "HOOK", "CAP", "#a", "instagram", "8:30 PM", "approve"):
            self.assertIn(s, c)


class TestConfig(unittest.TestCase):
    def test_dry_run_default(self):
        os.environ.pop("DRY_RUN", None)
        self.assertTrue(config.load()["dry_run"])

    def test_cannot_configure_away_approval(self):
        for k in config.FORBIDDEN_KEYS:
            p = config.ROOT / "config.json"
            existed = p.exists()
            old = p.read_text() if existed else None
            p.write_text(json.dumps({k: True}))
            try:
                with self.assertRaises(ValueError):
                    config.load()
            finally:
                p.write_text(old) if existed else p.unlink()

    def test_defaults_match_rules(self):
        c = config.load()
        self.assertEqual((c["max_posts_per_platform_per_hour"], c["max_posts_per_day"], c["bulk_confirm_above"]), (1, 5, 3))


class TestLimits(Base):
    def test_hourly_limit(self):
        safety.log_post("instagram", "a")
        with self.assertRaises(RuleViolation):
            safety.check_limits("instagram")

    def test_other_platform_ok_within_hour(self):
        safety.log_post("instagram", "a")
        safety.check_limits("facebook")

    def test_hour_passes(self):
        safety.log_post("instagram", "a", now=time.time() - 3700)
        safety.check_limits("instagram")

    def test_daily_limit(self):
        for i in range(5):
            safety.log_post(f"p{i}", "x", now=time.time() - 4000)
        with self.assertRaises(RuleViolation):
            safety.check_limits("instagram")

    def test_bulk_needs_second_confirmation(self):
        with self.assertRaises(RuleViolation):
            safety.check_limits("instagram", n_videos=4)
        safety.check_limits("instagram", n_videos=4, bulk_confirmed=True)


class TestRules(Base):
    def ok(self, cap, tags=("#a",)):
        safety.check_caption(cap + "\n" + CTA, list(tags))

    def test_good_caption(self):
        self.ok("Menu bhejte bhejte din nikal jaata hai?")

    def test_rejects_devanagari(self):
        with self.assertRaises(RuleViolation): self.ok("मेन्यू")

    def test_rejects_six_hashtags(self):
        with self.assertRaises(RuleViolation): self.ok("hi", tags=["#a"] * 6)

    def test_requires_cta(self):
        with self.assertRaises(RuleViolation): safety.check_caption("hi", [])

    def test_rejects_prices_and_10x(self):
        for bad in ("Sirf Rs 999 mein", "10x sales", "special offer"):
            with self.assertRaises(RuleViolation): self.ok(bad)

    def test_knocklane_needs_coming_soon(self):
        with self.assertRaises(RuleViolation): self.ok("Knocklane live hai")
        self.ok("Knocklane: Coming soon")

    def test_rejects_unsafe_claims(self):
        for bad in ("Free trial milega", "Sabse sasta setup", "Trusted by 50 owners", "Zero no-shows"):
            with self.assertRaises(RuleViolation): self.ok(bad)

    def test_rejects_competitor_names_and_live_knocklane(self):
        for bad in ("Petpooja se better", "Zomato commission kyun", "Knocklane is live. Coming soon"):
            with self.assertRaises(RuleViolation): self.ok(bad)

    def test_client_names_blocked(self):
        with self.assertRaises(RuleViolation): self.ok("Dui Kanya ne use kiya")

    def test_video_spec_ok_and_bad_aspect(self):
        safety.check_video_specs(self.v, ["instagram", "facebook"])
        wide = self.tmp / "w.mp4"; make_video(wide, 1920, 1080)
        with self.assertRaises(RuleViolation): safety.check_video_specs(wide, ["instagram"])

    def test_redacts_tokens(self):
        self.assertNotIn("EAAB1234567890abcdef", safety.redact("tok EAAB1234567890abcdef end"))

    def test_backup_keeps_last_7(self):
        old = safety.ROOT
        safety.ROOT = self.tmp
        try:
            (self.tmp / "data").mkdir()
            for _ in range(9):
                safety.backup(); time.sleep(1.05)
            self.assertEqual(len(list((self.tmp / "backups").iterdir())), 7)
        finally:
            safety.ROOT = old


if __name__ == "__main__":
    unittest.main()
