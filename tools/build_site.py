"""
Regenerate README.md and index.html (GitHub Pages landing page) from the
DayXX/readme.md files.

Each day's readme is expected to start with "# Day N: Title" and to contain a
"## Problem" section (its first paragraph becomes the card blurb) and an
"## Answers" list.

Usage: python tools/build_site.py
"""
import html
import re
from pathlib import Path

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
        blurb=strip_md(first_paragraph(section(md, "Problem"))),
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

day00 = (ROOT / "Day00").glob("*.cs")
readme = f"""# AdventOfCode {YEAR}

**[View Interactive Visualizations]({PAGES})**

Every day has a C# solution, an interactive browser visualization, and a short narrated
video that explains how the solution works.

## Build & Run

```bash
# Build entire solution
dotnet build AdventOfCode_{YEAR}.sln

# Run a specific day
dotnet run --project Day01 -- Day01/problem.txt
```

## Project Structure

| Folder | Description |
|--------|-------------|
| Day00  | Shared utilities library |
| Day01+ | Daily puzzle solutions (`Program.cs`, `readme.md`, `visualize.html`, `video/`) |
| tools/video | `aocvideo.py`, the toolkit that renders the narrated explainer videos |
| tools  | `embed_inputs.py` (inlines inputs into visualizers), `build_site.py` (regenerates this README and `index.html`) |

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
cards = []
for x in days:
    buttons = []
    if x["viz"]:
        buttons.append(f'<a href="{x["dir"]}/visualize.html">Launch Visualizer</a>')
    video = ""
    if x["video"]:
        poster = f'{x["dir"]}/video/poster.jpg'
        poster_attr = f' poster="{poster}"' if (ROOT / poster).exists() else ""
        video = (f'\n        <video controls preload="none"{poster_attr} src="{x["dir"]}/video/{x["dir"]}.mp4">'
                 f'</video>')
    buttons.append(f'<a class="alt" href="{REPO}/tree/main/{x["dir"]}">Solution &amp; notes</a>')
    cards.append(f"""      <div class="card">
        <div class="top"><span class="tag">Day {x['n']}</span><span class="stars">{solved(x)}</span></div>
        <h2>{html.escape(x['title'])}</h2>{video}
        <p>{html.escape(short(x['blurb']))}</p>
        <div class="buttons">{''.join(buttons)}</div>
      </div>""")

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Advent of Code {YEAR} - Visualizations</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ font-family: 'Segoe UI', Tahoma, sans-serif; background: #0f0f23; color: #ccc; margin: 0; padding: 40px 20px; min-height: 100vh; }}
  .container {{ max-width: 1100px; margin: 0 auto; }}
  h1 {{ text-align: center; color: #00cc00; font-size: 2.5em; margin-bottom: 10px; text-shadow: 0 0 12px rgba(0,204,0,0.5); }}
  .subtitle {{ text-align: center; color: #888; margin-bottom: 40px; }}
  a {{ color: #66aaff; text-decoration: none; }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 20px; }}
  .card {{ background: rgba(255,255,255,0.04); border: 1px solid #333366; border-radius: 12px; padding: 22px; display: flex; flex-direction: column; transition: transform 0.2s, box-shadow 0.2s; }}
  .card:hover {{ transform: translateY(-4px); box-shadow: 0 10px 30px rgba(0,0,0,0.4); }}
  .card h2 {{ color: #ffff66; margin: 10px 0; font-size: 1.3em; font-weight: 600; }}
  .card video {{ width: 100%; aspect-ratio: 16 / 9; border-radius: 8px; background: #000; margin: 0 0 14px; border: 1px solid #333366; }}
  .card p {{ color: #aaa; margin: 0 0 18px; line-height: 1.5; flex: 1; }}
  .tag {{ background: rgba(0,204,0,0.15); color: #00cc00; padding: 3px 10px; border-radius: 20px; font-size: 0.8em; }}
  .top {{ display: flex; justify-content: space-between; align-items: center; }}
  .stars {{ color: #ffff66; font-size: 0.85em; }}
  .buttons {{ display: flex; gap: 10px; flex-wrap: wrap; }}
  .buttons a {{ background: #1c6b1c; color: #fff; padding: 9px 16px; border-radius: 6px; font-weight: 500; }}
  .buttons a:hover {{ background: #00cc00; color: #0f0f23; }}
  .buttons a.alt {{ background: #2a2a55; }}
  .buttons a.alt:hover {{ background: #ffff66; color: #0f0f23; }}
  footer {{ text-align: center; margin-top: 50px; color: #666; font-size: 0.9em; }}
</style>
</head>
<body>
  <div class="container">
    <h1>Advent of Code {YEAR}</h1>
    <p class="subtitle">Every puzzle solved in C#, with an interactive visualization and a short narrated video | <a href="{REPO}">Source on GitHub</a></p>
    <div class="cards">
{chr(10).join(cards)}
    </div>
    <footer><p>Solutions in C# | <a href="https://adventofcode.com/{YEAR}">Advent of Code {YEAR}</a></p></footer>
  </div>
</body>
</html>
"""
(ROOT / "index.html").write_text(page, encoding="utf-8")
print(f"README.md and index.html regenerated for {len(days)} days")
