"""Footage editor for clips the owner provides (Flow clips, screen recordings). Free: ffmpeg only.
Rules (from the editor guide): never overwrite the original, never cut inside speech, keep text off faces and in the safe zone.
Word-level checks (repeated words, half words at a cut) need a speech-to-text model: not available offline here, so joins are reported for a human/ASR check."""
import re, subprocess
from pathlib import Path


def detect_silences(src, noise_db=-35, min_d=0.5):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af", f"silencedetect=n={noise_db}dB:d={min_d}", "-f", "null", "-"],
                       capture_output=True, text=True)
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(st, en))


def duration(src):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)]))


def keep_segments(total, silences, pad=0.15):
    """Speech segments to keep: each dead pause is cut but `pad` seconds are left on both sides so no word is clipped."""
    segs, cur = [], 0.0
    for s, e in silences:
        a, b = max(cur, 0.0), min(s + pad, total)
        if b - a > 0.05: segs.append((a, b))
        cur = max(e - pad, 0.0)
    if total - cur > 0.05: segs.append((cur, total))
    return segs


def trim_silence(src, dst, noise_db=-35, min_d=0.5, pad=0.15):
    src, dst = Path(src), Path(dst)
    if dst.resolve() == src.resolve(): raise ValueError("never overwrite the original video")
    segs = keep_segments(duration(src), detect_silences(src, noise_db, min_d), pad)
    f = "".join(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}];" for i, (a, b) in enumerate(segs))
    f += "".join(f"[v{i}][a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-filter_complex", f, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", str(dst)], check=True)
    joins, t = [], 0.0
    for a, b in segs[:-1]:
        t += b - a; joins.append(round(t, 2))
    return segs, joins
