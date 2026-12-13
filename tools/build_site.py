"""
Regenerate README.md and index.html (GitHub Pages landing page) from the
DayXX/readme.md files. Refresh the shared markup, CSS and controls in visualizers.

Each day's readme is expected to start with "# Day N: Title" and to contain a
"## Problem" section (its first paragraph is the fallback card blurb) and an
"## Answers" list.

Usage: python tools/build_site.py
"""

import re
from pathlib import Path

from webui.gallery import gallery
from webui.visualizer import build_visualizers

ROOT = Path(__file__).resolve().parents[1]
YEAR = 2026
REPO = "https://github.com/andrewboudreau/AdventOfCode_2026"
PAGES = "https://andrewboudreau.github.io/AdventOfCode_2026/"


def section(md: str, name: str) -> str:
    m = re.search(rf"^## {name}\s*\n(.*?)(?=^## |\Z)", md, re.S | re.M)
    return m.group(1).strip() if m else ""


def first_paragraph(s: str) -> str:
    for block in re.split(r"\n\s*\n", s):
        b = block.strip()
        if b and not b.startswith(("#", "```", "-", "|")):
            return " ".join(b.split())
    return ""


def short(s: str, limit: int = 170) -> str:
    """Keep whole sentences up to about `limit` characters for the landing-page cards."""
    out = ""
    for sent in re.split(r"(?<=[.!?])\s+", s):
        if out and len(out) + len(sent) > limit:
            break
        out = (out + " " + sent).strip()
    return out if len(out) <= limit + 60 else out[:limit].rsplit(" ", 1)[0] + "…"


def strip_md(s: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return s.replace("`", "").replace("**", "")


days = []
for d in sorted(ROOT.glob("Day[0-9][0-9]")):
    n = int(d.name[3:])
    if n == 0:
        continue
    readme = d / "readme.md"
    md = readme.read_text(encoding="utf-8") if readme.exists() else ""
    m = re.match(r"# Day \d+: (.+)", md)
    title = m.group(1).strip() if m else d.name
    answers = re.findall(r"^- (Part \d): `([^`]+)`", section(md, "Answers"), re.M)
    days.append(dict(
        n=n, dir=d.name, title=title,
        blurb=short(strip_md(first_paragraph(section(md, "Problem")))),
        viz=(d / "visualize.html").exists(),
        video=(d / "video" / f"{d.name}.mp4").exists(),
        stars=len(answers),
    ))

def solved(x):
    return {0: "", 1: "Part 1", 2: "Parts 1 & 2"}.get(x["stars"], "")


# ---------------------------------------------------------------- README.md
rows = []
for x in days:
    links = [f"[{x['dir']}]({x['dir']}/)"]
    if x["viz"]:
        links.append(f"[viz]({x['dir']}/visualize.html)")
    if x["video"]:
        links.append(f"[video]({x['dir']}/video/{x['dir']}.mp4)")
    rows.append(f"| {x['n']} | [{x['title']}](https://adventofcode.com/{YEAR}/day/{x['n']}) | "
                f"{solved(x)} | {' · '.join(links)} |")

readme = f"""# AdventOfCode {YEAR}

**[View Interactive Visualizations]({PAGES})**

Every day has a C# solution, an interactive browser visualization, and a short narrated
video that explains how the solution works.

## Build & Run

```bash
# Build entire solution
dotnet build AdventOfCode_{YEAR}.slnx

# Run a day (the input path is relative to the day's folder)
dotnet run --project Day01 -- problem.txt
dotnet run --project Day01 -- sample.txt

# Check every day against the recorded answers (tools/expected.json)
python tools/verify.py
```

## Project Structure

| Folder | Description |
|--------|-------------|
| Day00  | Shared library: `Input` (`ReadLines`, `ReadRecords`), `Output` (`ToConsole`), `CharGrid` (character maps with BFS) |
| Day01+ | Daily puzzle solutions (`Program.cs`, `readme.md`, `visualize.html`, `video/`) |
| tools/video | `aocvideo.py`, the toolkit that renders the narrated explainer videos |
| tools  | `verify.py` (regression check of every answer), `embed_inputs.py` (inlines inputs into visualizers), `build_site.py` (regenerates this README and `index.html`) |

## Solutions

| Day | Puzzle | Solved | Solution |
|-----|--------|-------|----------|
{chr(10).join(rows)}

## Videos

Each `DayXX/video/make_video.py` describes a handful of scenes (narration plus an animated
drawing function). `tools/video/aocvideo.py` speaks the narration with OpenAI's
`gpt-4o-mini-tts` model, times each scene to its audio, draws the frames with Pillow, and
encodes the result with ffmpeg.

```bash
# needs OPENAI_API_KEY, ffmpeg, Pillow
python Day01/video/make_video.py            # full render -> Day01/video/Day01.mp4
python Day01/video/make_video.py --snap     # one PNG per scene, for layout checks
python Day01/video/make_video.py --preview  # 1 fps, no narration
```

[{YEAR} Advent of Code](https://adventofcode.com/{YEAR}) Solutions in C#
"""
(ROOT / "README.md").write_text(readme, encoding="utf-8")

# ---------------------------------------------------------------- index.html
build_visualizers(ROOT, days, YEAR, REPO)
page = gallery(days, YEAR, REPO)
(ROOT / "index.html").write_text(page, encoding="utf-8")
print(f"README.md and index.html regenerated for {len(days)} days")
