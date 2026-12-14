"""Scene-card style (neon glow card, REC header, karaoke subtitles, services ticker). Original code, free tools only.
Everything is drawn inside the Instagram safe zone. Spec: {"style": "neon", "beats": [{"scene": "RUSH HOUR", "theme": [r,g,b],
"kind": "notify|table|flow|stack", "heading": "...", "sub": "...", ...}]}"""
import random
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from .reels import W, H, font, wrap, ease, FG

BG2 = (12, 10, 20)
CARD = (110, 420, 970, 1140)
TICKER = "WEBSITES & APPS  •  QR TABLE ORDERING  •  META & GOOGLE ADS  •  AUTOMATION  •  KNOCKLANE: COMING SOON  •  "
_base = {}


def tint(c, k):  # blend toward white
    return tuple(int(255 * k + v * (1 - k)) for v in c)


def base(idx, n, theme):
    key = (idx, n, tuple(theme))
    if key in _base: return _base[key]
    img = Image.new("RGB", (W, H), BG2)
    glow = Image.new("RGB", (W, H), (0, 0, 0)); ImageDraw.Draw(glow).rounded_rectangle(CARD, 56, outline=tuple(theme), width=14)
    img = ImageChops.add(img, glow.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(CARD, 56, fill=tint(theme, 0.9), outline=tuple(theme), width=6)
    d.ellipse([80, 268, 96, 284], fill=(255, 60, 80))
    d.text((106, 262), "REC  LAYNORTH STUDIOS", font=font(26), fill=(190, 190, 200))
    t = f"SCN {idx + 1:02d}/{n:02d}"; d.text((W - 80 - d.textlength(t, font=font(26)) - 330, 262), t, font=font(26), fill=(190, 190, 200))
    d.text((150, 478), "@laynorthstudios", font=font(30), fill=(60, 60, 70))
    t = f"{idx + 1:02d} / {n:02d}"; d.text((930 - d.textlength(t, font=font(30)), 478), t, font=font(30), fill=(120, 120, 130))
    d.rounded_rectangle([70, 1415, 1010, 1475], 30, fill=(24, 24, 32))
    d.rounded_rectangle([76, 1421, 330, 1469], 24, fill=tuple(theme))
    d.text((92, 1428), "FREE DEMO", font=font(32), fill=(16, 17, 20))
    _base[key] = img
    return img


def ticker(img, abs_t):
    f = font(30); strip = Image.new("RGB", (670, 48), (24, 24, 32)); d = ImageDraw.Draw(strip)
    tw = int(d.textlength(TICKER, font=f)); off = int(abs_t * 110) % tw
    x = -off
    while x < 670: d.text((x, 6), TICKER, font=f, fill=(200, 200, 210)); x += tw
    img.paste(strip, (340, 1421))


def karaoke(img, text, theme, t, vdur):
    d = ImageDraw.Draw(img); f = font(50); words = text.split()
    lens = [len(w) + 1 for w in words]; tot = sum(lens); span = max(vdur - 0.1, 0.5); cur, acc = 0, 0.0
    for i, l in enumerate(lens):
        if t - 0.15 >= acc / tot * span: cur = i
        acc += l
    lines, row = [], []
    for i, w in enumerate(words):
        if d.textlength(" ".join(x for x, _ in row + [(w, i)]), font=f) > 800 and row: lines.append(row); row = []
        row.append((w, i))
    lines.append(row)
    h = len(lines) * 66 + 30; y0 = 1395 - h
    d.rounded_rectangle([90, y0, 990, 1395], 30, fill=(24, 24, 32))
    for k, ln in enumerate(lines):
        total = d.textlength(" ".join(w for w, _ in ln), font=f); x = (W - total) / 2; y = y0 + 18 + k * 66
        for w, i in ln:
            tw = d.textlength(w, font=f)
            if i == cur: d.rounded_rectangle([x - 8, y - 2, x + tw + 8, y + 58], 14, fill=tint(theme, 0.1)); d.text((x, y), w, font=f, fill=(16, 17, 20))
            else: d.text((x, y), w, font=f, fill=FG)
            x += d.textlength(w + " ", font=f)


def white_card(d, box, r=26):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 + 6, y0 + 8, x1 + 6, y1 + 8], r, fill=(205, 205, 215))
    d.rounded_rectangle(box, r, fill=(255, 255, 255), outline=(225, 225, 232), width=2)


def kind_notify(d, b, t, theme):
    p = ease((t - 0.2) / 0.4); p2 = ease((t - 0.7) / 0.4); c = b["cards"]
    d.text((150, 535), b.get("heading", ""), font=font(64), fill=tuple(int(v * 0.6) for v in theme))
    y1 = 640 + int((1 - p) * 60)
    if p > 0.02:
        white_card(d, (150, y1, 600, y1 + 250))
        d.rounded_rectangle([175, y1 + 22, 175 + d.textlength(c[0]["pill"], font=font(26)) + 30, y1 + 62], 18, fill=(255, 225, 225))
        d.text((190, y1 + 27), c[0]["pill"], font=font(26), fill=(190, 40, 60))
        d.text((175, y1 + 85), c[0]["big"], font=font(44), fill=(30, 30, 40)); d.text((175, y1 + 150), c[0]["small"], font=font(30), fill=(110, 110, 120))
        d.ellipse([505, y1 + 15, 575, y1 + 85], fill=(255, 60, 80)); d.line([523, y1 + 33, 557, y1 + 67], fill=(255, 255, 255), width=8); d.line([557, y1 + 33, 523, y1 + 67], fill=(255, 255, 255), width=8)
    y2 = 800 + int((1 - p2) * 60)
    if p2 > 0.02:
        white_card(d, (470, y2, 930, y2 + 230))
        d.text((492, y2 + 25), c[1]["pill"], font=font(28), fill=(110, 110, 120)); d.text((492, y2 + 75), c[1]["big"], font=font(36), fill=(30, 30, 40))
        d.rounded_rectangle([492, y2 + 140, 905, y2 + 195], 14, fill=(238, 238, 244)); d.text((508, y2 + 148), c[1]["small"], font=font(28), fill=(110, 110, 120))
    if b.get("warn") and p2 > 0.5: d.polygon([(800, 600), (860, 700), (740, 700)], fill=(255, 205, 0)); d.text((792, 640), "!", font=font(60), fill=(60, 40, 0))
    d.text((150, 1085), "Sample data", font=font(26), fill=(120, 120, 130))


def kind_table(d, b, t, theme):
    p = ease(t / 0.5); d.rectangle([130, 540, 950, 1100], fill=(255, 213, 160))
    d.rectangle([130, 940, 950, 1100], fill=(120, 80, 70)); d.ellipse([230, 880, 850, 990], fill=(150, 100, 85))
    d.rounded_rectangle([430, 700, 650, 900], 14, fill=(255, 255, 255)); rnd = random.Random(7)  # QR stand
    for r in range(10):
        for c in range(10):
            if rnd.random() < 0.5 or (r < 3 and c < 3): d.rectangle([450 + c * 18, 720 + r * 16, 465 + c * 18, 733 + r * 16], fill=(20, 20, 25))
    d.rounded_rectangle([700, 640, 880, 920], 26, fill=(30, 30, 40)); d.rounded_rectangle([712, 660, 868, 890], 12, fill=(240, 250, 255))
    d.text((735, 690), "ORDER", font=font(34), fill=(30, 30, 40)); d.text((733, 760), "Table 7", font=font(30), fill=(90, 90, 100))
    d.rounded_rectangle([730, 820, 850, 868], 16, fill=tuple(theme))
    y = 700 + int(((t * 1.2) % 1) * 200); d.line([430, y, 650, y], fill=tuple(theme), width=6)  # scan beam
    d.text((150, 535), b.get("heading", ""), font=font(64), fill=tuple(int(v * 0.6) for v in theme))


def kind_flow(d, b, t, theme):
    nodes = b["nodes"]; cols = [(40, 190, 90), (60, 110, 240), (150, 70, 230), (240, 90, 60)]
    d.text((150, 535), b.get("heading", ""), font=font(64), fill=tuple(int(v * 0.6) for v in theme))
    n = len(nodes); xs = [220 + i * (530 // max(n - 1, 1)) for i in range(n)]; y = 760
    prog = (t * 0.45) % 1.0
    d.line([xs[0], y, xs[-1], y], fill=(190, 190, 200), width=6)
    d.line([xs[0], y, xs[0] + (xs[-1] - xs[0]) * min(prog * 1.2, 1), y], fill=tuple(theme), width=8)
    for i, (x, lab) in enumerate(zip(xs, nodes)):
        on = ease((t - 0.2 - i * 0.5) / 0.3)
        d.rounded_rectangle([x - 50, y - 50, x + 50, y + 50], 18, fill=cols[i % 4] if on > 0.3 else (210, 210, 218))
        f = font(30); lines = wrap(d, lab, f, 190)
        for k, l in enumerate(lines): d.text((x - d.textlength(l, font=f) / 2, y + 70 + k * 38), l, font=f, fill=(50, 50, 60))
    d.rounded_rectangle([150, 1000, 930, 1085], 14, fill=(16, 17, 24)); f = font(34); s = b.get("bar", "")
    d.text(((W - d.textlength(s, font=f)) / 2, 1020), s, font=f, fill=tuple(theme))


def kind_stack(d, b, t, theme):
    cols = [(40, 130, 240), (40, 190, 110), (150, 70, 230), (240, 70, 90)]
    d.text((150, 530), b.get("heading", ""), font=font(56), fill=tuple(int(v * 0.6) for v in theme))
    for i, (title, subt) in enumerate(b["items"]):
        p = ease((t - 0.15 - i * 0.25) / 0.3)
        if p <= 0: continue
        y = 610 + i * 105 + int((1 - p) * 30)
        d.rounded_rectangle([150, y, 930, y + 92], 16, fill=(255, 255, 255), outline=cols[i % 4], width=4)
        d.rounded_rectangle([166, y + 18, 208, y + 60], 8, fill=cols[i % 4]); d.text((178, y + 20), str(i + 1), font=font(32), fill=(255, 255, 255))
        d.text((228, y + 6), title, font=font(34), fill=(30, 30, 40)); d.text((228, y + 50), subt, font=font(26), fill=(120, 120, 130))
    d.rounded_rectangle([200, 1052, 880, 1118], 18, fill=(16, 17, 24)); f = font(32); s = b.get("cta", "FREE DEMO: WHATSAPP 99031 33664")
    d.text(((W - d.textlength(s, font=f)) / 2, 1068), s, font=f, fill=tuple(theme))


KINDS = {"notify": kind_notify, "table": kind_table, "flow": kind_flow, "stack": kind_stack}


def draw_scene(b, idx, n, t, dur, vdur, abs_t, total):
    theme = b["theme"]; img = base(idx, n, theme).copy(); d = ImageDraw.Draw(img)
    f = font(56); s = b["scene"]; d.text(((W - d.textlength(s, font=f)) / 2, 325), s, font=f, fill=tuple(theme))
    for i in range(n):  # progress strip inside the card
        x0 = 150 + i * 200; d.rounded_rectangle([x0, 440, x0 + 180, 450], 5, fill=(215, 215, 222))
        fill = 1.0 if i < idx else (min(1.0, t / dur) if i == idx else 0)
        if fill: d.rounded_rectangle([x0, 440, x0 + int(180 * fill), 450], 5, fill=tuple(theme))
    KINDS[b["kind"]](d, b, t, theme)
    tc = f"TC {int(abs_t // 3600):02d}:{int(abs_t // 60) % 60:02d}:{int(abs_t) % 60:02d}:{int((abs_t % 1) * 30):02d}"
    d.text((W - 80 - d.textlength(tc, font=font(26)), 262), tc, font=font(26), fill=(190, 190, 200))
    karaoke(img, b["sub"], theme, t, vdur); ticker(img, abs_t)
    return img
