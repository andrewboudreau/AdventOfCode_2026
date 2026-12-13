"""
aocvideo - tiny toolkit for making narrated Advent of Code explainer videos.

A video is a list of Scenes. Each scene has narration text and a draw function.
The narration is spoken with OpenAI TTS; the scene lasts as long as its audio
(plus a little padding) and draw(img, d, p) is called for every frame with p
going 0 -> 1 across the scene, so it can animate.

    from aocvideo import *
    scenes = [
        Scene("Welcome to day one.", lambda img, d, p: title_card(d, "Day 1", "Dusty Shed", p)),
    ]
    render(scenes, "Day01/video/Day01.mp4")

Requires: Pillow, numpy, ffmpeg on PATH, OPENAI_API_KEY in the environment.
TTS results are cached in tools/video/.tts-cache keyed by text+voice, so
re-rendering after a visual tweak costs nothing.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
FPS = 30

TTS_MODEL = "gpt-4o-mini-tts"
TTS_VOICE = "cedar"
TTS_INSTRUCTIONS = (
    "You are a friendly, calm programming teacher narrating a short explainer video "
    "about an Advent of Code puzzle. Speak clearly at a relaxed, even pace with warm "
    "enthusiasm. Read numbers naturally."
)

HERE = Path(__file__).resolve().parent
CACHE = HERE / ".tts-cache"

# ---------------------------------------------------------------- palette
BG = (15, 15, 35)          # AoC navy
PANEL = (28, 28, 58)
FG = (204, 204, 204)
DIM = (110, 110, 140)
GREEN = (0, 204, 0)
GOLD = (255, 255, 102)
RED = (255, 90, 90)
BLUE = (100, 160, 255)
CYAN = (90, 220, 220)
ORANGE = (255, 170, 60)
PURPLE = (190, 130, 255)
PALETTE = [GREEN, GOLD, BLUE, RED, CYAN, ORANGE, PURPLE]

_FONT_DIR = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
_font_cache: dict = {}


def font(size: int, mono: bool = False, bold: bool = False) -> ImageFont.FreeTypeFont:
    key = (size, mono, bold)
    if key not in _font_cache:
        if mono:
            names = ["consolab.ttf" if bold else "consola.ttf", "DejaVuSansMono.ttf"]
        else:
            names = ["segoeuib.ttf" if bold else "segoeui.ttf", "DejaVuSans.ttf"]
        for n in names:
            p = _FONT_DIR / n
            if p.exists():
                _font_cache[key] = ImageFont.truetype(str(p), size)
                break
        else:
            _font_cache[key] = ImageFont.load_default(size)
    return _font_cache[key]


# ---------------------------------------------------------------- easing / helpers
def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease(p):
    """Smoothstep ease-in-out."""
    p = clamp(p)
    return p * p * (3 - 2 * p)


def seg(p, a, b):
    """Map p in [a,b] to [0,1] (clamped). Handy for staging within a scene."""
    return clamp((p - a) / (b - a)) if b > a else float(p >= a)


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))


def fade(color, t):
    """Fade a color in from the background."""
    return mix(BG, color, clamp(t))


# ---------------------------------------------------------------- drawing primitives
def text(d: ImageDraw.ImageDraw, xy, s, size=32, color=FG, mono=False, bold=False, anchor="la"):
    d.text(xy, str(s), font=font(size, mono, bold), fill=color, anchor=anchor)


def text_width(s, size=32, mono=False, bold=False):
    return font(size, mono, bold).getlength(str(s))


def wrap(s: str, size: int, max_w: float, mono=False) -> list[str]:
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_width(t, size, mono) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def paragraph(d, xy, s, size=30, color=FG, max_w=1100, line_h=1.35, mono=False):
    x, y = xy
    for line in wrap(s, size, max_w, mono):
        text(d, (x, y), line, size, color, mono)
        y += int(size * line_h)
    return y


def panel(d, box, fill=PANEL, radius=14, outline=None):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2)


def header(d, day: int, title: str):
    """Small persistent header strip used on content scenes."""
    text(d, (40, 28), f"Advent of Code 2026", 22, DIM)
    text(d, (W - 40, 28), f"Day {day}: {title}", 22, GREEN, anchor="ra")
    d.line((40, 64, W - 40, 64), fill=PANEL, width=2)


def title_card(d, day: int, title: str, p: float, subtitle: str = "How it works"):
    a = ease(seg(p, 0, 0.25))
    text(d, (W / 2, H / 2 - 80), "Advent of Code 2026", 34, fade(DIM, a), anchor="mm")
    text(d, (W / 2, H / 2), f"Day {day}", 92, fade(GREEN, a), bold=True, anchor="mm")
    text(d, (W / 2, H / 2 + 80), title, 48, fade(GOLD, ease(seg(p, 0.1, 0.35))), anchor="mm")
    text(d, (W / 2, H / 2 + 150), subtitle, 28, fade(FG, ease(seg(p, 0.2, 0.45))), anchor="mm")
    _stars(d, p)


def _stars(d, p):
    import random
    rnd = random.Random(7)
    for _ in range(60):
        x, y = rnd.randrange(W), rnd.randrange(H)
        tw = 0.5 + 0.5 * math.sin(p * 12 + x * 0.05 + y)
        d.point((x, y), fill=fade(GOLD, 0.25 + 0.5 * tw))


def code_block(d, xy, lines: list[str], size=24, reveal: float = 1.0, highlight: int | None = None,
               width: int | None = None):
    """Draw code with a panel behind it. reveal 0..1 types lines in."""
    x, y = xy
    lh = int(size * 1.4)
    w = width or int(max((text_width(l, size, True) for l in lines), default=100) + 40)
    panel(d, (x, y, x + w, y + lh * len(lines) + 30))
    shown = reveal * len(lines)
    for i, line in enumerate(lines):
        if i >= shown:
            break
        frac = clamp(shown - i)
        cy = y + 15 + i * lh
        if highlight == i:
            d.rectangle((x + 4, cy - 2, x + w - 4, cy + lh - 4), fill=(50, 50, 95))
        visible = line[: int(len(line) * frac) if frac < 1 else len(line)]
        cut = visible.find("//")
        code, comment = (visible, "") if cut < 0 else (visible[:cut], visible[cut:])
        text(d, (x + 20, cy), code, size, FG, mono=True)
        if comment:
            text(d, (x + 20 + text_width(code, size, True), cy), comment, size, DIM, mono=True)
    return y + lh * len(lines) + 30


def bar_chart(d, box, items: list[tuple[str, float]], p=1.0, colors=None, highlight=None, value_fmt=str):
    """Horizontal bars. items = [(label, value)], grows with p."""
    x0, y0, x1, y1 = box
    if not items:
        return
    mx = max(v for _, v in items) or 1
    n = len(items)
    bh = (y1 - y0) / n
    lw = 110
    for i, (label, v) in enumerate(items):
        y = y0 + i * bh
        w = (x1 - x0 - lw - 80) * (v / mx) * ease(p)
        c = (colors[i] if colors else GREEN) if highlight is None or i in highlight else DIM
        text(d, (x0 + lw - 12, y + bh / 2), label, int(min(28, bh * 0.6)), FG, mono=True, anchor="rm")
        d.rounded_rectangle((x0 + lw, y + bh * 0.15, x0 + lw + max(w, 10), y + bh * 0.85), radius=4, fill=c)
        if p > 0.6:
            text(d, (x0 + lw + w + 10, y + bh / 2), value_fmt(v), int(min(26, bh * 0.55)),
                 fade(FG, seg(p, 0.6, 1)), anchor="lm")


def grid(d, origin, cells: list[str], cell=24, colors: dict | None = None, gap=2, show_chars=False):
    """Draw a character grid; colors maps char -> fill color (or a callable (r,c,ch)->color)."""
    ox, oy = origin
    for r, row in enumerate(cells):
        for c, ch in enumerate(row):
            if callable(colors):
                col = colors(r, c, ch)
            else:
                col = (colors or {}).get(ch, PANEL)
            if col is None:
                continue
            x, y = ox + c * cell, oy + r * cell
            d.rectangle((x, y, x + cell - gap, y + cell - gap), fill=col)
            if show_chars:
                text(d, (x + (cell - gap) / 2, y + (cell - gap) / 2), ch, int(cell * 0.6), BG, mono=True,
                     anchor="mm")


def answer_card(d, p, label="Part 1", value="", note=""):
    a = ease(seg(p, 0, 0.3))
    text(d, (W / 2, H / 2 - 70), label, 40, fade(FG, a), anchor="mm")
    text(d, (W / 2, H / 2 + 10), str(value), 88, fade(GOLD, ease(seg(p, 0.15, 0.45))), bold=True, mono=True,
         anchor="mm")
    if note:
        text(d, (W / 2, H / 2 + 100), note, 28, fade(DIM, ease(seg(p, 0.3, 0.6))), anchor="mm")
    _stars(d, p)


# ---------------------------------------------------------------- scenes & rendering
DrawFn = Callable[[Image.Image, ImageDraw.ImageDraw, float], None]


@dataclass
class Scene:
    narration: str
    draw: DrawFn
    pad: float = 0.6       # seconds of silence after narration
    min_seconds: float = 2.0


def tts(text_: str, voice: str = TTS_VOICE) -> Path:
    CACHE.mkdir(exist_ok=True)
    key = hashlib.sha256(json.dumps([TTS_MODEL, voice, TTS_INSTRUCTIONS, text_]).encode()).hexdigest()[:24]
    out = CACHE / f"{key}.wav"
    if out.exists():
        return out
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise SystemExit("OPENAI_API_KEY is not set")
    body = json.dumps({
        "model": TTS_MODEL, "voice": voice, "input": text_,
        "instructions": TTS_INSTRUCTIONS, "response_format": "wav",
    }).encode()
    req = urllib.request.Request("https://api.openai.com/v1/audio/speech", data=body, headers={
        "Authorization": f"Bearer {api_key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    tmp = out.with_suffix(".tmp")
    tmp.write_bytes(data)
    # normalise to 24k mono wav with a correct header (streamed wav headers can have bogus lengths)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-ar", "24000", "-ac", "1", str(out)],
                   check=True)
    tmp.unlink()
    return out


def audio_seconds(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def render(scenes: list[Scene], out: str | Path, preview: bool = False):
    """Render scenes to an mp4. preview=True skips TTS and renders at 1 fps for quick layout checks."""
    out = Path(out)
    build = out.parent / "build"
    build.mkdir(parents=True, exist_ok=True)

    fps = 1 if preview else FPS
    durations, audio = [], []
    for i, s in enumerate(scenes):
        if preview:
            dur = max(s.min_seconds, len(s.narration.split()) / 2.6) + s.pad
            a = None
        else:
            a = tts(s.narration)
            dur = max(s.min_seconds, audio_seconds(a) + s.pad)
        durations.append(dur)
        audio.append(a)
        print(f"  scene {i + 1}/{len(scenes)}: {dur:5.1f}s  {s.narration[:60]}...")

    # Audio track: each clip padded to its scene length, then concatenated.
    audio_path = build / "narration.wav"
    if not preview:
        parts = []
        for i, (a, dur) in enumerate(zip(audio, durations)):
            p = build / f"a{i:02d}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(a), "-af", f"apad=whole_dur={dur:.3f}",
                            "-ar", "24000", "-ac", "1", str(p)], check=True)
            parts.append(p)
        lst = build / "audio.txt"
        lst.write_text("".join(f"file '{p.name}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-c", "copy", str(audio_path)], check=True)

    # Video: pipe raw RGB frames into ffmpeg.
    video_only = build / "video.mp4"
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                            "-crf", "20", "-pix_fmt", "yuv420p", str(video_only)], stdin=subprocess.PIPE)
    total = 0
    for s, dur in zip(scenes, durations):
        n = max(1, round(dur * fps))
        for f in range(n):
            img = Image.new("RGB", (W, H), BG)
            d = ImageDraw.Draw(img)
            s.draw(img, d, f / max(1, n - 1))
            enc.stdin.write(img.tobytes())
            total += 1
    enc.stdin.close()
    enc.wait()

    if preview:
        os.replace(video_only, out.with_name(out.stem + ".preview.mp4"))
        print(f"preview -> {out.with_name(out.stem + '.preview.mp4')}")
        return

    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video_only), "-i", str(audio_path),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
                    str(out)], check=True)
    print(f"{out}  ({sum(durations):.1f}s, {total} frames)")


def snapshot(scene: Scene, p: float, out: str | Path):
    """Render one frame of a scene to PNG (for README thumbnails / quick checks)."""
    img = Image.new("RGB", (W, H), BG)
    scene.draw(img, ImageDraw.Draw(img), p)
    img.save(out)


def read_input(path) -> list[str]:
    return [l for l in Path(path).read_text().splitlines()]
