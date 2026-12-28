#!/usr/bin/env python3
"""Weekly Idea Tank: puts a finished weekly set on the site, in its own section.

    python3 weekly_tank.py --add FOLDER YYYY-MM-DD
        FOLDER holds the weekly page (index.html) and its PDF (DSE-Idea-Tank-YYYY-MM-DD.pdf). The date is the Monday.
        Writes weekly/<date>/ (page, PDF, cover picture) and the entry in weekly.json.
        Then run: python3 generate.py --build

The stories must have passed a separate checker agent first (routine/content_rules.md, only scores of 4 or 5).
The page keeps its own weekly design. This script only changes what differs on the site: a way back to HKDSE Daily,
a menu that wraps (no sideways scrolling) and a plain PDF link.
"""
import json
import os
import re
import shutil
import sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(HERE, "weekly.json")

SITE_CSS = """
/* on HKDSE Daily */
.home-bar{background:#fff;color:#15172b;padding:0 max(4vw,16px);font-weight:800;font-size:16px}
.home-bar a{display:inline-flex;align-items:center;gap:8px;min-height:48px;text-decoration:none}
.home-bar svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
.nav .scroll{flex-wrap:wrap;overflow:visible}
.nav a{display:inline-flex;align-items:center;min-height:44px}
@media(max-width:899px){.nav a{padding:6px 12px}}
a.pdf{display:inline-flex;align-items:center;text-decoration:none}
@media print{.home-bar{display:none !important}}
"""
BACK = ('<div class="home-bar"><a href="../../#weekly"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
        'HKDSE Daily</a></div>')


def _once(pattern: str, new: str, text: str) -> str:
    out, n = re.subn(pattern, lambda m: new, text, count=1, flags=re.S)
    if n != 1:
        sys.exit(f"❌ The weekly page has changed shape. Not found: {pattern}")
    return out


def _site_page(html: str, pdf: str) -> str:
    html = re.sub(r'<meta name="claude:search"[^>]*>\n?', '<meta name="description" content="Five Hong Kong news stories turned into '
                  'ideas, examples and phrases for DSE English writing and speaking.">\n', html, count=1)
    html = _once(r"</style>", SITE_CSS + "</style>", html)
    html = _once(r"<body>", "<body>\n" + BACK, html)
    html = _once(r'<button class="pdf"[^>]*>.*?</button>', f'<a class="pdf" href="{pdf}" download>下載 PDF 筆記</a>', html)
    html = _once(r'<p class="pdfmsg"[^>]*></p>', "", html)
    return _once(r"const PDF = .*?\n\}\);\n", "", html)


def _read_stories_and_shoot(page_path: str, cover: str) -> list[dict]:
    """Open the page once: read the story list and take the cover picture (4:5, like the Idea Bank covers)."""
    from playwright.sync_api import sync_playwright
    png = cover + ".png"
    with sync_playwright() as p:
        exe = next((e for e in ("/usr/bin/google-chrome", "/usr/bin/chromium") if os.path.exists(e)), None)
        b = p.chromium.launch(executable_path=exe, args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 864, "height": 1080}, reduced_motion="reduce")
        fonts = os.environ.get("WEEKLY_FONTS_CSS")          # local @font-face file, for a workspace that blocks Google Fonts
        if fonts:
            pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
        pg.goto("file://" + os.path.abspath(page_path))
        if fonts:
            pg.add_style_tag(url="file://" + os.path.abspath(fonts))
        stories = pg.evaluate("""()=>[...document.querySelectorAll('.entry')].map((s,i)=>{
            const h=s.querySelector('h2'), z=h.querySelector('.zh').textContent.trim();
            return {id:s.id, short:document.querySelectorAll('.chip')[i].textContent.trim(), zh:z,
                    en:[...h.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').trim()}})""")
        pg.emulate_media(media="print")
        pg.wait_for_timeout(1200)
        pg.screenshot(path=png, clip={"x": 0, "y": 0, "width": 864, "height": 1080})
        b.close()
    from PIL import Image
    Image.open(png).convert("RGB").save(cover, "WEBP", quality=86)
    os.remove(png)
    return stories


def add(folder: str, day: str) -> None:
    monday = date.fromisoformat(day)
    if monday.weekday():
        sys.exit("❌ The date must be the Monday of the week.")
    pdf = f"DSE-Idea-Tank-{day}.pdf"
    out = os.path.join(HERE, "weekly", day)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(folder, "index.html"), encoding="utf-8") as f:
        html = _site_page(f.read(), pdf)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    shutil.copy(os.path.join(folder, pdf), os.path.join(out, pdf))
    stories = _read_stories_and_shoot(os.path.join(out, "index.html"), os.path.join(out, "cover.webp"))
    if len(stories) < 3 or not all(s["en"] and s["zh"] for s in stories):
        sys.exit("❌ Could not read the stories from the page.")
    weeks = []
    if os.path.exists(INDEX):
        with open(INDEX, encoding="utf-8") as f:
            weeks = [w for w in json.load(f) if w["date"] != day]
    weeks.append({"date": day, "end": (monday + timedelta(days=6)).isoformat(), "stories": stories})
    weeks.sort(key=lambda w: w["date"], reverse=True)
    with open(INDEX, "w", encoding="utf-8") as f:
        json.dump(weeks, f, ensure_ascii=False, indent=1)
    print(f"✅ weekly/{day}: {len(stories)} stories. Now run: python3 generate.py --build")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--add":
        add(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
        sys.exit(2)
