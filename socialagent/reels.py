"""Free reel maker: Pillow frames + Kokoro voice + synthesized music + ffmpeg. 1080x1920, 30fps.
Original effects: chat bubbles, checklist ticks, headline box, order notification."""
import json, math, re, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from .config import ROOT

W, H, FPS, SR = 1080, 1920, 30, 24000
BG, FG, ACC, GREY = (16, 17, 20), (255, 255, 255), (255, 212, 0), (44, 46, 52)
SAFE = (60, 250, 1020, 1500)  # x0, y0, x1, y1: Instagram UI covers the top ~250px and bottom ~420px
DEVANAGARI = re.compile(r"[\u0900-\u097F]")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_fc = {}


def font(sz):
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FONT, sz)
    return _fc[sz]


def ease(t):  # 0..1 ease-out
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]


def centered(d, text, y, sz, fill=FG, maxw=900, alpha=1.0):
    f = font(sz); col = tuple(int(c * alpha + BG[i] * (1 - alpha)) for i, c in enumerate(fill))
    for ln in wrap(d, text, f, maxw):
        d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=col); y += int(sz * 1.2)
    return y


# ---------- effects: each draws into ImageDraw d at local time t (sec) of a beat lasting dur ----------
def fx_text(d, b, t, dur):
    p = ease(t / 0.25); centered(d, b["cap"], 760 + int((1 - p) * 60), 112, ACC if b.get("accent") else FG, alpha=p)


def fx_chat(d, b, t, dur):
    bubbles = b["bubbles"]; n = len(bubbles); y = 330
    for i, bub in enumerate(bubbles):
        t0 = 0.15 + i * min(0.55, (dur - 0.6) / max(n, 1))
        p = ease((t - t0) / 0.28)
        if p <= 0: continue
        f = font(52); lines = wrap(d, bub["text"], f, 640)
        bw = max(d.textlength(l, font=f) for l in lines) + 70; bh = len(lines) * 64 + 44
        out = bub.get("side") == "out"
        x = W - 90 - bw if out else 70
        yy = y + int((1 - p) * 50)
        col = (37, 211, 102) if out else GREY
        d.rounded_rectangle([x, yy, x + bw, yy + bh], 36, fill=tuple(int(c * p + BG[i] * (1 - p)) for i, c in enumerate(col)))
        tc = (16, 17, 20) if out else FG
        for k, l in enumerate(lines): d.text((x + 35, yy + 22 + k * 64), l, font=f, fill=tc)
        if bub.get("link"):
            d.rounded_rectangle([x + 20, yy + bh + 8, x + bw - 20, yy + bh + 120], 20, fill=(255, 255, 255))
            d.text((x + 40, yy + bh + 22), "Order here  >", font=font(46), fill=(16, 17, 20))
            d.text((x + 40, yy + bh + 74), "laynorth order link", font=font(30), fill=(90, 90, 90))
            bh += 130
        y += bh + 28
    centered(d, b["cap"], 950, 92, ACC, alpha=ease(t / 0.3))


def fx_box(d, b, t, dur):
    p = ease(t / 0.3); f = font(84); ln = wrap(d, b["cap"], f, 800)
    h = len(ln) * 100 + 80; w = int(900 * p); x0, y0 = (W - w) // 2, 860 - h // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 30, fill=ACC)
    if p > 0.8:
        for k, l in enumerate(ln): d.text(((W - d.textlength(l, font=f)) / 2, y0 + 40 + k * 100), l, font=f, fill=(16, 17, 20))


def fx_checklist(d, b, t, dur):
    items = b["items"]; y = 380
    for i, it in enumerate(items):
        t0 = 0.2 + i * min(0.5, (dur - 0.8) / max(len(items), 1)); p = ease((t - t0) / 0.25)
        d.rounded_rectangle([120, y, 200, y + 80], 18, outline=FG, width=5)
        if p > 0:
            q = [(138, y + 42), (155, y + 60), (186, y + 20)]
            d.line(q[:2] if p < 0.5 else q, fill=ACC, width=12)
        d.text((240, y + 6), it, font=font(70), fill=(FG if p > 0 else (110, 110, 110))); y += 150
    centered(d, b["cap"], 1020, 92, ACC, alpha=ease(t / 0.3))


def fx_notify(d, b, t, dur):
    p = ease(t / 0.35); y = 360 - int((1 - p) * 120)
    d.rounded_rectangle([80, y, W - 80, y + 480], 44, fill=(34, 36, 42))
    d.rounded_rectangle([120, y + 40, 200, y + 120], 18, fill=ACC)
    d.text((225, y + 48), "New order", font=font(54), fill=FG); d.text((225, y + 112), "just now", font=font(34), fill=(150, 150, 150))
    for k, l in enumerate(b.get("lines", ["Table 4 | 2 x Chicken Roll", "Paid online | Ready in 15 min"])):
        d.text((120, y + 190 + k * 70), l, font=font(46), fill=FG)
    d.text((120, y + 400), "Sample data", font=font(34), fill=ACC)
    centered(d, b["cap"], 900, 92, ACC, alpha=ease((t - 0.2) / 0.3))


def fx_cta(d, b, t, dur):
    p = ease(t / 0.3); centered(d, b["cap"], 650, 100, ACC, alpha=p)
    centered(d, b.get("sub", "WhatsApp: 99031 33664"), 950, 80, FG, alpha=p)


def fx_timeline(d, b, t, dur):
    items = b["items"]; n = len(items); y0 = 380; step = 150
    prog = min(1.0, max(0.0, (t - 0.2) / max(0.5, dur - 1.0)))
    d.line([(170, y0 + 22), (170, y0 + 22 + int((n - 1) * step * prog))], fill=ACC, width=8)
    d.line([(170, y0 + 22 + int((n - 1) * step * prog)), (170, y0 + 22 + (n - 1) * step)], fill=(70, 72, 80), width=8)
    for i, it in enumerate(items):
        on = prog >= i / max(n - 1, 1) - 1e-6; y = y0 + i * step
        d.ellipse([148, y, 192, y + 44], fill=ACC if on else BG, outline=ACC if on else (110, 110, 110), width=6)
        d.text((240, y - 8), it, font=font(64), fill=FG if on else (110, 110, 110))
    centered(d, b["cap"], 1020, 92, ACC, alpha=ease(t / 0.3))


def fx_stat(d, b, t, dur):
    # A stat card must be labelled sample data (or carry a number the owner confirmed): no invented numbers.
    if not (b.get("sample") or b.get("confirmed")):
        raise ValueError("stat beat needs sample=true or confirmed=true")
    p = ease(t / 0.3); st = b["stat"]
    d.rounded_rectangle([140, 400, 940, 820], 44, fill=(38, 40, 48), outline=(90, 92, 100), width=3)
    f = font(180); d.text(((W - d.textlength(st["value"], font=f)) / 2, 440), st["value"], font=f, fill=tuple(int(c * p + BG[i] * (1 - p)) for i, c in enumerate(ACC)))
    f2 = font(56); d.text(((W - d.textlength(st["label"], font=f2)) / 2, 670), st["label"], font=f2, fill=FG)
    if b.get("sample"): d.text((190, 760), "Sample data", font=font(34), fill=ACC)
    centered(d, b["cap"], 900, 92, ACC, alpha=ease((t - 0.2) / 0.3))


def fx_spotlight(d, b, t, dur):
    p = ease(t / 0.3); hl = {w.lower().strip(".,!?") for w in b.get("hl", [])}; f = font(104); y = 640
    lines = wrap(d, b["cap"], f, 880)
    for ln in lines:
        x = (W - d.textlength(ln, font=f)) / 2
        for w in ln.split():
            on = w.lower().strip(".,!?") in hl
            col = ACC if on else (95, 97, 105)
            d.text((x, y), w, font=f, fill=tuple(int(c * p + BG[i] * (1 - p)) for i, c in enumerate(col)))
            if on: d.rectangle([x, y + 112, x + d.textlength(w, font=f), y + 122], fill=ACC)
            x += d.textlength(w + " ", font=f)
        y += 130


def draw_sub(d, text):
    f = font(54); lines = wrap(d, text, f, 820); h = len(lines) * 68 + 36; bottom = 1470
    w = max(d.textlength(l, font=f) for l in lines) + 60; x0 = (W - w) / 2
    d.rounded_rectangle([x0, bottom - h, x0 + w, bottom], 28, fill=(30, 32, 38))
    for k, l in enumerate(lines): d.text(((W - d.textlength(l, font=f)) / 2, bottom - h + 20 + k * 68), l, font=f, fill=FG)


def draw_beat(d, b, t, dur):
    FX[b.get("fx", "text")](d, b, t, dur)
    if b.get("sub"): draw_sub(d, b["sub"])

FX = {"timeline": fx_timeline, "stat": fx_stat, "spotlight": fx_spotlight, "text": fx_text, "chat": fx_chat, "box": fx_box, "checklist": fx_checklist, "notify": fx_notify, "cta": fx_cta}


# ---------- audio ----------
def speak(text, lang, voice, kokoro):
    s, sr = kokoro.create(text, voice=voice, speed=1.0, lang=lang)
    return np.asarray(s, dtype=np.float32), sr


def music(n):
    t = np.arange(n) / SR; m = np.zeros(n)
    for f in (110, 164.8, 220, 277.2): m += np.sin(2 * math.pi * f * t) * 0.05
    m *= 0.6 + 0.4 * np.sin(2 * math.pi * 0.25 * t)
    beat = (np.sin(2 * math.pi * 55 * t) * np.exp(-((t * 2) % 1) * 9)) * 0.12
    return (m + beat).astype(np.float32)


def whoosh(n_total, at):
    n = int(0.35 * SR); rng = np.random.default_rng(1); x = rng.standard_normal(n)
    x = np.convolve(x, np.ones(40) / 40, "same") * np.sin(np.linspace(0, math.pi, n)) * 0.18
    out = np.zeros(n_total, np.float32); i = int(at * SR); out[i:i + n] = x[:max(0, min(n, n_total - i))]
    return out


def render(spec_path, kokoro=None):
    spec = json.loads(Path(spec_path).read_text()); name = Path(spec_path).stem
    out_dir = ROOT / "output" / "reels"; out_dir.mkdir(parents=True, exist_ok=True)
    if kokoro is None:
        from kokoro_onnx import Kokoro
        kokoro = Kokoro(str(ROOT / "models/kokoro-v1.0.onnx"), str(ROOT / "models/voices-v1.0.bin"))
    for b in spec["beats"]:
        onscreen = json.dumps({k: v for k, v in b.items() if k != "text"}, ensure_ascii=False)
        if DEVANAGARI.search(onscreen): raise ValueError(f"Devanagari on screen in beat {b.get('cap') or b.get('scene')!r}: use Roman Hinglish")
    voice, lang = spec.get("voice", "hm_omega"), spec.get("lang", "hi")
    beats, t = [], 0.0
    for b in spec["beats"]:
        a = speak(b["text"], b.get("lang", lang), b.get("voice", voice), kokoro) if b.get("text") else (np.zeros(0, np.float32), 24000)
        dur = max(b.get("min_dur", 1.6), len(a[0]) / a[1] + 0.45)
        beats.append((b, a[0], t, dur)); t += dur
    total = t; n = int(total * SR)
    voice_track = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for b, a, t0, dur in beats:
        i = int((t0 + 0.1) * SR); voice_track[i:i + len(a)] += a[:max(0, n - i)]; sfx += whoosh(n, t0)
    audio = voice_track + music(n) * 0.5 + sfx
    audio = audio / max(1.0, np.abs(audio).max() / 0.9)
    wav = out_dir / f"{name}.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((audio * 32767).astype(np.int16).tobytes())
    mp4 = out_dir / f"{name}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-", "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
        "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fr in range(int(total * FPS)):
        tt = fr / FPS
        if spec.get("style") == "neon":
            from . import neon
            idx = next((i for i, (_, _, t0, dur) in enumerate(beats) if t0 <= tt < t0 + dur), len(beats) - 1)
            b, a, t0, dur = beats[idx]
            img = neon.draw_scene(b, idx, len(beats), tt - t0, dur, len(a) / 24000, tt, total)
            d = ImageDraw.Draw(img); d.rectangle([0, H - 14, int(W * tt / total), H], fill=tuple(b["theme"]))
            ff.stdin.write(img.tobytes()); continue
        img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
        for b, _, t0, dur in beats:
            if t0 <= tt < t0 + dur: draw_beat(d, b, tt - t0, dur); break
        d.rectangle([0, H - 14, int(W * tt / total), H], fill=ACC)  # progress bar
        d.text((70, 265), "@laynorthstudios", font=font(40), fill=(150, 150, 150))
        ff.stdin.write(img.tobytes())
    ff.stdin.close(); ff.wait()
    return mp4, total
