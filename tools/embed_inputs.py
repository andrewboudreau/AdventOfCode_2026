"""
Embed a day's input files into its visualize.html so the page is self-contained
(works from file:// and on GitHub Pages).

The page declares placeholders like
    <script type="text/plain" id="input-sample"></script>
    <script type="text/plain" id="input-problem"></script>
and this script fills them with DayXX/sample.txt and DayXX/problem.txt
(any id="input-NAME" maps to NAME.txt). Re-running replaces the old contents.

Usage: python tools/embed_inputs.py Day01 [Day02 ...]   (or no args for all days)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAT = re.compile(r'(<script type="text/plain" id="input-([\w-]+)">)(.*?)(</script>)', re.S)


def embed(day_dir: Path):
    page = day_dir / "visualize.html"
    if not page.exists():
        return
    html = page.read_text(encoding="utf-8")

    def sub(m):
        src = day_dir / f"{m.group(2)}.txt"
        if not src.exists():
            return m.group(0)
        data = src.read_text(encoding="utf-8").replace("</script", "<\\/script")
        return m.group(1) + data + m.group(4)

    new = PAT.sub(sub, html)
    if new != html:
        page.write_text(new, encoding="utf-8", newline="\n")
        print(f"embedded inputs into {page.relative_to(ROOT)}")


days = [ROOT / a for a in sys.argv[1:]] or sorted(ROOT.glob("Day[0-9][0-9]"))
for d in days:
    embed(d)
