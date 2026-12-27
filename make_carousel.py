#!/usr/bin/env python3
"""Turns chosen news stories into 7-slide Instagram carousels (1080 × 1350) in the site's own look.

    python3 make_carousel.py carousel.json OUT
        carousel.json: a list of stories, written by the daily routine (fields: see routine/carousels.md)
        OUT/project/*.dc.html + canvas.json   editable slides for a Design canvas, Gemini cover prompt beside each row
        OUT/png/<id>-<n>.png                  finished pictures (the cover waits for its Gemini image)
        OUT/captions.txt                      caption and hashtags for each post
"""
import html
import json
import os
import re
import sys
from datetime import datetime, timezone

from generate import load_archive

HANDLE = "@buddy.gogo.dse"
# background, text, highlighter: the same colours as the site
PALETTE = {
    "tech": ("#2b4dff", "#fff", "#ffe45c"),
    "school": ("#ffc93d", "#15172b", "#fff"),
    "env": ("#0f7a48", "#fff", "#c8f169"),
    "hk": ("#d9272e", "#fff", "#ffe45c"),
    "pop": ("#ff93c9", "#15172b", "#fff"),
    "social": ("#6a3fd8", "#fff", "#c8f169"),
    "econ": ("#0d4344", "#fff", "#ffc93d"),
    "health": ("#8ce3cf", "#15172b", "#fff"),
    "global": ("#82c9ff", "#15172b", "#fff"),
    "urban": ("#ff8350", "#15172b", "#fff"),
    "law": ("#1d2454", "#fff", "#ff9f7d"),
    "career": ("#c9e265", "#15172b", "#fff"),
    "sports": ("#ffb199", "#15172b", "#fff"),
    "arts": ("#a01c69", "#fff", "#ffc4e2"),
    "family": ("#ffdcb8", "#15172b", "#ff9763"),
}
_NAMES = dict(zip(PALETTE, ("bright blue", "warm yellow", "deep green", "red", "pink", "violet", "dark teal", "mint green", "sky blue", "orange",
                          "navy", "lime green", "peach", "magenta", "cream")))
INK, PAPER = "#15172b", "#ffffff"
FONTS = ("https://fonts.googleapis.com/css2?family=Gabarito:wght@400;600;700;800;900"
         "&family=Noto+Sans+HK:wght@400;500;700;900&display=swap")

STYLE = """
body{margin:0}
.s{font-family:'Gabarito','Noto Sans HK',sans-serif;display:flex;flex-direction:column;padding:72px 76px 56px}
:where(.s) :where(p,h1,h2,h3){margin:0}
.zh{font-family:'Noto Sans HK',sans-serif}
.s h2{font:900 84px/1.12 'Noto Sans HK',sans-serif;letter-spacing:-2px}
.en{font-size:49px;line-height:1.34;font-weight:600}
.tr{font:400 34px/1.55 'Noto Sans HK',sans-serif;margin-top:18px}
.lab{font:900 38px/1.3 'Noto Sans HK',sans-serif;margin-bottom:14px}
mark{color:#15172b;padding:0 .12em;border-radius:.1em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.foot{margin-top:auto;padding-top:28px;display:flex;justify-content:space-between;font-size:27px;font-weight:600}
h1 mark{display:inline-block;line-height:1.08;margin-block:.06em}
.row{padding:34px 0;border-top:3px solid currentColor}
"""


def esc(t: str) -> str:
    return html.escape(t or "", quote=False)


def hl(text: str, keys, colour: str) -> str:
    """Highlight each key phrase once."""
    t = esc(text)
    for k in sorted([k for k in (keys if isinstance(keys, list) else [keys]) if k], key=len, reverse=True):
        t = re.sub(re.escape(esc(k)), lambda m: f'<mark style="background:{colour}">{m[0]}</mark>', t, count=1, flags=re.I)
    return t


def slides(a: dict, c: dict, look: tuple) -> list[tuple[str, str, str, str]]:
    """(title, background, text colour, body)"""
    col, fg, mk = look
    s, ct = a["slides"], a["cover_text"]
    on_white = "#ffe45c"
    big = max(len(l) for l in ct["zh_title"])
    size = min(190, int(900 / max(big, 4)))
    title = "".join(f"<div>{hl(l, ct.get('zh_hl'), mk)}</div>" for l in ct["zh_title"])
    out = [("Cover", col, fg, f"""
<div style="width:928px;height:640px;border-radius:32px;overflow:hidden"><div data-picture-slot style="width:928px;height:640px;box-sizing:border-box;display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,.35);font-size:28px">Cover image · 封面圖 (Gemini)</div></div>
<h1 class="zh" style="font-weight:900;font-size:{size}px;line-height:1.2;letter-spacing:-3px;margin-top:40px">{title}</h1>
<p style="font-size:44px;font-weight:700;line-height:1.2;margin-top:24px">{esc(ct['en'])}</p>""")]
    out.append(("News", PAPER, INK, f"""
<h2>30 秒睇新聞</h2>
<div style="margin-top:48px"><p class="lab">發生咩事？</p><p class="en">{hl(s['background_en'], s.get('background_hl'), on_white)}</p><p class="tr">{esc(s['background_zh'])}</p></div>
<div style="margin-top:56px"><p class="lab">點解值得寫？</p><p class="en">{hl(s['analysis_en'], s.get('analysis_hl'), on_white)}</p><p class="tr">{esc(s['analysis_zh'])}</p></div>"""))
    half = "box-sizing:border-box;padding:66px 76px 56px;height:675px;display:flex;flex-direction:column"
    out.append(("Both sides", col, fg, f"""
<div style="margin:-72px -76px -56px"><div style="{half}"><h2>支持 <span style="font-family:Gabarito">For</span></h2><p class="en" style="font-size:44px;margin-top:32px">{hl(s['support_en'], s.get('support_hl'), mk)}</p><p class="tr">{esc(s['support_zh'])}</p></div>
<div style="{half};background:{INK};color:#fff"><h2>反對 <span style="font-family:Gabarito">Against</span></h2><p class="en" style="font-size:44px;margin-top:32px">{hl(s['oppose_en'], s.get('oppose_hl'), '#ffe45c')}</p><p class="tr">{esc(s['oppose_zh'])}</p>FOOT</div></div>"""))
    out.append(("Phrases", PAPER, INK, "<h2>執四個 phrase 走</h2><div style=\"margin-top:36px\">" + "".join(
        f'<div class="row"><p style="font-size:52px;font-weight:800;line-height:1.2">{esc(p["en"])} <span class="zh" style="font-weight:700;font-size:36px;margin-left:8px">{esc(p["zh"])}</span></p>'
        f'<p style="font-size:40px;line-height:1.36;margin-top:14px">{hl(p["sample"], p.get("hl") or p["en"], on_white)}</p></div>' for p in c["phrases"][:4]) + "</div>"))
    out.append(("Use it", col, fg, "<h2>一單新聞，三種寫法</h2><div style=\"margin-top:40px\">" + "".join(
        f'<div class="row"><p style="font-size:56px;font-weight:800;line-height:1.2">{esc(u["type"])} <span class="zh" style="font-weight:700;font-size:38px;margin-left:8px">{esc(u["type_zh"])}</span></p>'
        f'<p style="font-size:44px;line-height:1.32;margin-top:14px">{esc(u["angle"])}</p><p class="tr" style="margin-top:8px">{esc(u["angle_zh"])}</p></div>' for u in c["uses"][:3]) + "</div>"))
    out.append(("Speaking", INK, "#ffffff", f"""
<h2>口試：一個 turn</h2><p class="en" style="margin-top:36px;color:{col if fg == INK else '#ffe45c'}">{esc(c['speaking_q'])}</p>
<p style="font-size:44px;line-height:1.42;margin-top:36px">{hl(c['turn_en'], c.get('turn_hl', []), '#ffe45c')}</p><p class="tr" style="margin-top:24px">{esc(c['turn_zh'])}</p>"""))
    lv = c["level_up"]
    out.append(("Level up", col, fg, f"""
<h2>句子升級</h2><p class="lab" style="margin-top:36px">Level 3</p><p style="font-size:44px;line-height:1.36;text-decoration:line-through;text-decoration-thickness:3px">{esc(lv['before'])}</p>
<p class="lab" style="margin-top:36px">Level 5**</p><p class="en" style="font-size:52px">{hl(lv['after'], lv.get('hl', []), mk)}</p><p class="tr">{esc(lv['after_zh'])}</p>
<p class="zh" style="font-weight:700;font-size:36px;line-height:1.45;margin-top:32px;border-top:3px solid currentColor;padding-top:26px">{esc(lv['why_zh'])}</p>
<p class="zh" style="font-weight:900;font-size:44px;line-height:1.35;margin-top:36px">全文同詞彙表：link in bio<br>收藏咗先，寫作嗰陣攞嚟用</p>"""))
    return out


def dc(title: str, bg: str, fg: str, body: str, n: int, total: int) -> str:
    foot = f'<div class="foot"><span>HKDSE Daily · {HANDLE}</span><span>{n}/{total}</span></div>'
    body = body.replace("FOOT", foot) if "FOOT" in body else body + foot
    return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<title>{esc(title)}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="{FONTS}">
<style>{STYLE}</style>
</helmet>
<div class="s" style="width: 1080px; height: 1350px; box-sizing: border-box; position: relative; overflow: hidden; background: {bg}; color: {fg}">{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1080,"height":1350}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
"""


def gemini_prompt(a: dict, key: str) -> str:
    return (f"Editorial photo-illustration for a Hong Kong student news post. {a['image_scene'].rstrip()} One clear subject, simple "
            f"uncluttered background, natural light, with {_NAMES[key]} as an accent colour. No identifiable faces, no real people, "
            "no text or letters, no logos, no flags. Aspect ratio 3:2, landscape.")


def main(src: str, out: str) -> None:
    arc = {a["id"]: a for a in load_archive()["articles"]}
    items = json.load(open(src, encoding="utf-8"))
    proj, png = os.path.join(out, "project"), os.path.join(out, "png")
    os.makedirs(proj, exist_ok=True)
    os.makedirs(png, exist_ok=True)
    date_today = datetime.now(timezone.utc).date().isoformat()
    canvas = {"v": 3, "createdOnFiles": {"v": 1, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}, "title": f"HKDSE Daily news carousels {date_today}", "launch": {"view": "canvas"}, "pages": [], "boards": {}, "order": [],
              "notes": {}, "noteOrder": [], "designSystems": []}
    caps, files, keys, used = [], [], list(PALETTE), set()
    for r, c in enumerate(items):
        a = arc[c["id"]]
        k = next(k for k in [a["category"].split()[0]] + keys if k not in used)   # every carousel of the day has its own colour
        used.add(k)
        y = r * 1770
        made = slides(a, c, PALETTE[k])
        for n, (t, bg, fg, body) in enumerate(made, 1):
            name = "Main.dc.html" if r == 0 and n == 1 else f"{a['id']}-{n}.dc.html"
            h = dc(f"{a['id']} {t}", bg, fg, body, n, len(made))
            open(os.path.join(proj, name), "w", encoding="utf-8").write(h)
            files.append((h, os.path.join(png, f"{a['id']}-{n}.png")))
            canvas["boards"][name] = {"x": (n - 1) * 1160, "y": y, "w": 1080, "h": 1350, "title": f"{r + 1}.{n} {t}"}
            canvas["order"].append(name)
        canvas["notes"][f"t{r}"] = {"kind": "title1", "x": 0, "y": y - 260, "text": f"{r + 1} · {a['headline']}", "maxW": 7000, "w": 240}
        canvas["notes"][f"g{r}"] = {"x": 7 * 1160, "y": y, "w": 560, "size": 40, "fill": "orange", "text": "Gemini cover prompt: " + gemini_prompt(a, k)}
        canvas["notes"][f"c{r}"] = {"x": 7 * 1160 + 640, "y": y, "w": 560, "size": 40, "fill": "blue", "text": "Caption: " + c["caption"]}
        canvas["noteOrder"] += [f"t{r}", f"g{r}", f"c{r}"]
        caps.append(f"{r + 1}. {a['headline']}\n\n{c['caption']}\n\nGemini cover prompt:\n{gemini_prompt(a, k)}\n")
    json.dump(canvas, open(os.path.join(proj, "canvas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(out, "captions.txt"), "w", encoding="utf-8").write("\n\n".join(caps))

    from playwright.sync_api import sync_playwright
    from idea_bank import _font_links
    with sync_playwright() as p:
        pg = p.chromium.launch().new_page(viewport={"width": 1080, "height": 1350})
        for h, path in files:
            head = re.search(r"<helmet>(.*?)</helmet>", h, re.S)[1]
            body = re.search(r"</helmet>(.*?)</x-dc>", h, re.S)[1]
            tmp = os.path.abspath(os.path.join(out, "slide.html"))
            open(tmp, "w", encoding="utf-8").write(f'<!doctype html><html lang="zh-Hant"><meta charset="utf-8">{_font_links(head)}{re.sub("<link[^>]*>", "", head)}{body}')
            pg.goto("file://" + tmp)
            pg.evaluate("document.fonts.ready.then(()=>1)")
            over = pg.evaluate("""()=>{const s=document.querySelector('.s'),f=document.querySelector('.foot').getBoundingClientRect();
              return s.scrollHeight>1351||s.scrollWidth>1081||f.bottom>1320||f.top-(document.querySelector('.foot').previousElementSibling.getBoundingClientRect().bottom)<0}""")
            if over:
                print(f"  ✗ {os.path.basename(path)}: too much text, shorten it")
            pg.screenshot(path=path)
        os.remove(tmp)
    print(f"✅ {len(items)} carousels, {len(files)} slides in {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    main(sys.argv[1], sys.argv[2])
