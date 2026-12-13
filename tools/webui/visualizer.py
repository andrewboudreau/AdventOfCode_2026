"""Inline the shared interface, keeping each day runnable from a single HTML file."""
import re
from html import escape
from pathlib import Path

from .icons import icon

HERE = Path(__file__).parent


def navigation(days, day, year, repo):
    n = day["n"]
    i = days.index(day)
    links = []
    for index, label, arrow in [(i-1, "Previous", "left"), (i+1, "Next", "right")]:
        if 0 <= index < len(days):
            other = days[index]
            name = f'{label} day · {escape(other["title"])}'
            links.append(f'<a href="../{other["dir"]}/visualize.html" title="{name}" '
                         f'aria-label="{name}">{icon(arrow)}</a>')
    video = f'<a href="video/{day["dir"]}.mp4">{icon("video")} Video</a>' if day["video"] else ""
    return f"""<nav>
  <a class="home" href="../index.html#{day['dir']}">{icon("grid")} All days</a>
  <a href="https://adventofcode.com/{year}/day/{n}">Puzzle {icon("external")}</a>
  {video}
  <a href="{repo}/tree/main/{day['dir']}" title="Solution and notes">{icon("code")} Code</a>
</nav>
<header>
  <h1><span>Day {n:02}</span> {escape(day["title"])}</h1>
  <div class="arrows">{''.join(links)}</div>
</header>"""


def playback():
    return f"""<div id="result" role="status"></div>
<progress id="progress" max="1" value="0" aria-label="Visualization progress"></progress>
<div id="controls">
  <button id="play" aria-keyshortcuts="Space">{icon("play")}{icon("pause")}<span>Play</span></button>
  <button id="reset">{icon("restart")} Restart</button>
  <button id="finish">{icon("finish")} Skip to end</button>
  <label>Speed <input type="range" id="speed" min="0" max="100"></label>
</div>"""


def build_visualizers(root, days, year, repo):
    pages = [d for d in days if d["viz"]]
    css = (HERE / "player.css").read_text(encoding="utf-8")
    js = (HERE / "player.js").read_text(encoding="utf-8")
    for day in pages:
        path = root / day["dir"] / "visualize.html"
        original = page = path.read_text(encoding="utf-8")
        sections = {
            "theme": f"<style>\n{css}</style>",
            "navigation": navigation(pages, day, year, repo),
            "expand": f'<button id="expand" aria-label="Expand visualization" title="Expand visualization">{icon("expand")}</button>',
            "playback": playback(),
            "player": f"<script>\n{js}</script>",
        }
        for key, content in sections.items():
            start, end = f"<!-- {key} -->", f"<!-- /{key} -->"
            page = re.sub(f"{start}.*?{end}", lambda m: f"{start}\n{content}\n{end}", page, flags=re.S)
        if original != page:
            path.write_text(page, encoding="utf-8", newline="\n")
