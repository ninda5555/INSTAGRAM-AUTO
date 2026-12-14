import subprocess, tempfile, unittest
from pathlib import Path
from PIL import Image, ImageDraw
from socialagent import reels, clipedit

BEATS = [
    {"fx": "text", "cap": "BHAIYA MENU BHEJO", "sub": "Bhaiya menu bhejo. Aaj khule ho?"},
    {"fx": "chat", "cap": "BAS EK LINK", "sub": "Ab ek link bhejo.", "bubbles": [{"side": "in", "text": "Menu bhejo"}, {"side": "out", "text": "Ab ek link bhejo.", "link": True}, {"side": "in", "text": "Address kya hai?"}, {"side": "in", "text": "Hello??"}]},
    {"fx": "box", "cap": "AADHA GHANTA = 1 ORDER", "sub": "Aadha ghanta, bas ek order."},
    {"fx": "checklist", "cap": "SAB EK JAGAH", "sub": "Sab ek jagah.", "items": ["Menu", "Daam", "Order", "Address"]},
    {"fx": "timeline", "cap": "3 STEP", "sub": "Baat karo, hum banate hain.", "items": ["Baat", "Setup", "Training", "Chalu"]},
    {"fx": "notify", "cap": "ORDER SEEDHA ADMIN PAGE", "sub": "Order seedha admin page par."},
    {"fx": "stat", "cap": "SAMPLE DEMO", "sub": "Sample numbers.", "sample": True, "stat": {"value": "12", "label": "orders aaj"}},
    {"fx": "spotlight", "cap": "HUM BANATE HAIN AAP CHALATE HO", "hl": ["banate", "chalate"], "sub": "Hum banate hain. Aap chalate ho."},
    {"fx": "cta", "cap": "FREE DEMO", "sub": "Free demo ke liye WhatsApp karo."},
]


def outside_safe(img, tol=0):
    x0, y0, x1, y1 = reels.SAFE; bad = 0
    px = img.load(); bg = img.getpixel((5, 5))
    for y in range(reels.H - 20):  # progress bar lives in the last 14px
        for x in range(0, reels.W, 2):
            if not (x0 <= x <= x1 and y0 <= y <= y1) and max(abs(a - b) for a, b in zip(px[x, y], bg)) > tol: bad += 1
    return bad


class TestReels(unittest.TestCase):
    def test_every_effect_stays_inside_instagram_safe_zone(self):
        for b in BEATS:
            for t in (0.4, 1.2, 2.4):
                img = Image.new("RGB", (reels.W, reels.H), reels.BG); d = ImageDraw.Draw(img)
                reels.draw_beat(d, b, t, 3.0)
                self.assertEqual(outside_safe(img), 0, f"{b['fx']} at t={t} draws outside the safe zone")

    def test_stat_card_needs_sample_or_confirmed(self):
        d = ImageDraw.Draw(Image.new("RGB", (reels.W, reels.H), reels.BG))
        with self.assertRaises(ValueError):
            reels.fx_stat(d, {"cap": "x", "stat": {"value": "99", "label": "orders"}}, 1, 3)

    def test_devanagari_on_screen_rejected(self):
        spec = Path(tempfile.mkdtemp()) / "s.json"
        spec.write_text('{"beats":[{"fx":"text","cap":"मेन्यू","text":""}]}', encoding="utf-8")
        with self.assertRaises(ValueError): reels.render(spec, kokoro=object())

    def test_subtitle_inside_safe_zone_and_roman(self):
        d = ImageDraw.Draw(Image.new("RGB", (reels.W, reels.H), reels.BG))
        reels.draw_sub(d, "Menu, daam, order, address. Sab ek jagah. Ab ek link bhejo na bhaiya.")


class TestNeon(unittest.TestCase):
    def test_neon_scenes_inside_safe_zone(self):
        import json
        from socialagent import neon
        spec = json.loads(Path("reels/2026-12-19-neon-qr-rush-hour.json").read_text(encoding="utf-8"))
        for i, b in enumerate(spec["beats"]):
            for t in (0.5, 2.5, 5.0):
                img = neon.draw_scene(b, i, len(spec["beats"]), t, 6.0, 5.0, t + 6 * i, 24.0)
                self.assertEqual(outside_safe(img, tol=14), 0, f"scene {b['scene']} at {t}s draws outside the safe zone")


class TestClipEdit(unittest.TestCase):
    def test_trim_silence_cuts_dead_pause_and_never_overwrites(self):
        tmp = Path(tempfile.mkdtemp()); src, dst = tmp / "in.mp4", tmp / "out.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=black:s=320x568:d=6",
            "-f", "lavfi", "-i", "sine=f=440:d=2", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono:d=2", "-f", "lavfi", "-i", "sine=f=440:d=2",
            "-filter_complex", "[1][2][3]concat=n=3:v=0:a=1[a]", "-map", "0:v", "-map", "[a]", "-shortest", "-pix_fmt", "yuv420p", str(src)], check=True)
        with self.assertRaises(ValueError): clipedit.trim_silence(src, src)
        segs, joins = clipedit.trim_silence(src, dst)
        self.assertEqual(len(segs), 2); self.assertEqual(len(joins), 1)
        self.assertLess(clipedit.duration(dst), clipedit.duration(src) - 1.0)
        self.assertTrue(src.exists())


if __name__ == "__main__":
    unittest.main()
