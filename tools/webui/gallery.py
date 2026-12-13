from html import escape
from pathlib import Path
from string import Template

from .icons import icon

SUMMARIES = {
    1: "Count container IDs and find the three most and least common values.",
    2: "Compare a farm robot’s route before and after it picks the longest hop each turn.",
    3: "Find groups of four trees that form perfect squares, even at an angle.",
    4: "Recover the shortest repeating patterns hidden in damaged barcodes.",
    5: "Explore every number a microwave can display with a few unusual buttons.",
    6: "Untangle the wiring of an airfield to put each light back in its place.",
    7: "Follow a chain of coordinates to locate a missing shovel and solve for X.",
    8: "Trace letters back to their source to read a password in a huge string.",
    9: "Repair a circuit board by joining broken traces into a single loop.",
    10: "Guide robots through icy mazes to reach shelter in the fewest moves.",
    11: "Trace a warehouse program to match item numbers with storage locations.",
    12: "Find the shortest path through a workshop trillions of cells wide.",
}


def card(day, repo):
    folder, n = day["dir"], day["n"]
    title = escape(day["title"])
    code = f'{repo}/tree/main/{folder}'
    target = f'{folder}/visualize.html' if day["viz"] else code
    buttons = []
    if day["viz"]:
        buttons.append(f'<a class="primary" href="{target}" aria-label="Visualize {title}">{icon("chart")} Visualize</a>')
    if day["video"]:
        buttons.append(f'<a class="video" href="{folder}/video/{folder}.mp4" aria-label="Video for {title}">{icon("video")} Video</a>')
    buttons.append(f'<a href="{code}" title="Solution and notes on GitHub" aria-label="Code and notes for {title}">{icon("code")} Code</a>')
    # Three columns by four rows in the puzzle illustration sheet.
    art = f' style="--col:{(n-1)%3};--row:{(n-1)//3}"' if n <= 12 else ""
    return f"""    <article id="{folder}" aria-labelledby="title-{n}">
      <a class="cover" href="{target}" tabindex="-1" aria-label="Day {n:02} · {title}"{art}><span>Day {n:02}</span></a>
      <div class="summary">
        <div class="heading">
          <h3 id="title-{n}"><a href="{target}">{title}</a></h3>
          <span class="stars" role="img" aria-label="{day['stars']} stars" title="{day['stars']} of 2 parts solved">{icon('star') * day['stars']}</span>
        </div>
        <p>{escape(SUMMARIES.get(n, day['blurb']))}</p>
      </div>
      <div class="actions">{''.join(buttons)}</div>
    </article>"""


def gallery(days, year, repo):
    template = Template(Path(__file__).with_name("index.html").read_text(encoding="utf-8"))
    return template.substitute(
        year=year, repo=repo, earned=sum(day["stars"] for day in days), total=len(days)*2,
        cards="\n".join(card(day, repo) for day in days),
        **{name: icon(name) for name in ("star", "github", "external", "search", "grid", "list", "close")},
    )
