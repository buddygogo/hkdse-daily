#!/usr/bin/env python3
"""Idea bank: brings the Buddy Gogo Instagram carousels onto the site.

    python3 idea_bank.py --import FOLDER canvas.json [YYYY-MM-DD]
        FOLDER holds the slide files (*.dc.html, any file names) of a carousel canvas. Draws every slide as a picture in
        ideas/<no>/, collects the phrases, and writes a draft to idea_draft.json.
    python3 idea_bank.py --covers FOLDER
        Draws the cover (slide 1) of every draft, in its own design, once the draft has its English line (cover_en). A Gemini
        picture is used when FOLDER holds it as <asset id>.png/.webp/.jpg, or as cover-<no>.webp for an empty space; an empty picture space shows the English line.
    python3 idea_bank.py --publish
        Adds the drafts that idea_review.json passed to idea_bank.json. Then run: python3 generate.py --build

"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
BANK, DRAFT, REVIEW = (os.path.join(HERE, f) for f in ("idea_bank.json", "idea_draft.json", "idea_review.json"))
FONTS = os.path.expanduser("~/.cache/hkdse-fonts")
KINDS = {"idea bank": "ideas", "phrase bank": "phrases", "example bank": "examples", "speaking": "speaking",
         "upgrade room": "upgrade", "angle bank": "angles", "角度庫": "angles", "freebie": "notes", "quiz": "quiz"}
CJK = "\u3400-\u9fff"
# Lines that only make sense inside Instagram
SWAPS = [(r"留言「[^」]*」[^<]*", "完整詞組喺下面"), (r"留言一句，我幫你升級", "試吓自己升級一句"), (r"，?tag 同學一齊挑戰", "，同學一齊挑戰"), (r"(\d\d / \d\d) →", r"\1 ↓"), (r"swipe 落去([^<→]*)→?", r"碌落去\1"), (r"SWIPE →", "↓"), (r"完整版喺免費筆記[^<]*", ""),
         (r"文末留言[^<]*", ""), (r"答案喺最後一頁", "答案喺後面"), (r" · PAPER 2", ""),
         (r"<p[^>]*>Gemini cover prompt.*?</p>", ""),
         (r"向左滑 →", "向下睇 ↓"), (r"6/6 全中？留言 “5\*\*”[^<]*", "6/6 全中？你已經係 5** 級"), (r"留言你嘅答案，再揭答案 →", "諗好答案，再向下睇 ↓"),
         (r"YOUR TURN · 留言話我知", "YOUR TURN"), (r"(你會揀邊 3 個角度寫？)留言[^<]*", r"\1"), (r"答案喺第 4–5 頁", "答案喺後面"),
         (r"留言用其中一個(造句|詞組造句)", r"試用其中一個\1"), (r"留言你會揀邊個", "諗吓你會揀邊個"), (r"留言寫低你嘅預測", "寫低你嘅預測"),
         (r"留言你答啱幾多題", "你答啱幾多題"), (r"留言你(拎到幾多分|嘅分數)", r"你\1"), (r"留言你嘅改寫", "寫低你嘅改寫"), (r"留言你嘅提議", "講出你嘅提議"), (r" · @dse\.buddy\.english", ""),
         (r"Share 俾", "分享俾")]
ASKS = re.compile(r"Comment\s*(?:<[^>]+>|\s)*[\"“]|留言\s*[A-Z]{3,}")       # a slide that only asks for comments is left out

COLLECT = """()=>{
 const cjk=/[\\u3400-\\u9fff]/, clean=t=>t.replace(/\\s+/g,' ').trim(), out=[], text=[];
 const block=e=>[...e.children].some(c=>['DIV','P','H1','H2','H3','UL','LI'].includes(c.tagName));
 const words=t=>t.split(' ').length;
 const en=t=>/^[A-Za-z][A-Za-z0-9 ,.'’()\\/+…*-]*$/.test(t)&&!/[.!?]$/.test(t.replace(/…$/,''))&&words(t)>1&&words(t)<=9;
 const zh=t=>cjk.test(t)&&!/[·↓0-9]|詞組|：/.test(t)&&!/[A-Za-z]{3}/.test(t)&&t.length<=22&&!/[。？！]$/.test(t);
 document.querySelectorAll('body *').forEach(e=>{
  if(['STYLE','SCRIPT'].includes(e.tagName))return;
  const t=clean(e.innerText||'');
  if(t&&!block(e)&&!(e.parentElement&&!block(e.parentElement)&&e.parentElement!==document.body))text.push(t);
  if(!t||e.children.length&&block(e)||/^H[1-6]$/.test(e.tagName))return;
  const n=e.nextElementSibling, nt=n?clean(n.innerText||''):'';
  if(en(t)&&zh(nt))out.push([t,nt]);
  const m=t.match(/^([^\\u3400-\\u9fff]{4,70}?)\\s+([\\u3400-\\u9fff…].*)$/);
  if(m&&en(clean(m[1]))&&zh(m[2]))out.push([clean(m[1]),m[2]]);
 });
 const big=[...document.querySelectorAll('body *')].filter(e=>e.scrollWidth>1082||e.getBoundingClientRect().bottom>1352).length;
 return {phrases:out,text:text,over:big};}"""


# English on the cover: the full line where the Gemini picture is missing, the key phrase as a sticker where there is one
COVER = """([line, keys])=>{
 const root=document.querySelector('.s')||document.body.firstElementChild, rs=getComputedStyle(root);
 const all=[...root.querySelectorAll('*')], play=all.some(e=>getComputedStyle(e).fontFamily.includes('Playfair'));
 const face=play?"'Playfair Display',serif":rs.fontFamily, esc=t=>t.replace(/&/g,'&amp;').replace(/</g,'&lt;');
 if(/^["']?Noto (Sans|Serif)/.test(face)){const q=t=>t.replace(/[“”]/g,'"').replace(/[‘’]/g,"'"); line=q(line); keys=keys.map(q);}  // Chinese fonts draw curly quotes a full character wide
 let bg=rs.backgroundColor, fg=rs.color; if(bg==='rgba(0, 0, 0, 0)')bg='#fff';
 const slot=root.querySelector('[data-picture-slot]'), img=root.querySelector('img');
 if(slot){
  const ss=getComputedStyle(slot), solid=play?bg:ss.backgroundColor, ink=play?fg:ss.color;
  let t=esc(line); keys.forEach(k=>{const i=t.toLowerCase().indexOf(esc(k).toLowerCase()); if(i>=0)t=t.slice(0,i)+`<b style="background:linear-gradient(transparent 11%,${ink} 11%);color:${solid};font-weight:inherit;padding:0 .14em;-webkit-box-decoration-break:clone;box-decoration-break:clone">`+t.slice(i,i+esc(k).length)+'</b>'+t.slice(i+esc(k).length)});
  slot.innerHTML=`<div style="width:100%;font-family:${face.replace(/"/g,"'")};font-weight:900;line-height:1.42;color:${ink};text-wrap:balance">${t}</div>`;
  slot.style.boxSizing='border-box'; slot.style.padding='40px 52px'; slot.style.overflow='hidden';
  const d=slot.firstElementChild; let z=148; do{d.style.fontSize=z+'px';z-=4}while(z>60&&(d.scrollHeight>slot.clientHeight-80||d.scrollWidth>d.clientWidth));
 } else if(img){
  if(getComputedStyle(img).position==='absolute')return true;   // a small picture in the corner: the design keeps its own English title
  if(getComputedStyle(img).marginTop==='0px'&&getComputedStyle(img).flexGrow==='0')img.style.cssText='margin-top:7px;width:100%;height:500px;min-height:500px;display:block;object-fit:cover';
  const b=img.getBoundingClientRect(), d=document.createElement('div');
  let t=esc(line);
  keys.forEach(k=>{const i=t.toLowerCase().indexOf(esc(k).toLowerCase()), n=esc(k).length; if(i>=0)t=t.slice(0,i)+`<b style="background:linear-gradient(transparent 9%,${fg} 9%);color:${bg};font-weight:inherit;padding:0 .16em;-webkit-box-decoration-break:clone;box-decoration-break:clone">`+t.slice(i,i+n)+'</b>'+t.slice(i+n)});
  d.innerHTML=t;
  d.style.cssText=`position:absolute;box-sizing:border-box;left:${b.left+24}px;bottom:${1350-b.bottom+24}px;width:${b.width-48}px;padding:20px 30px 24px;background:${bg};color:${fg};font-family:${face.replace(/"/g,"'")};font-weight:900;font-size:62px;line-height:1.42;text-wrap:balance`;
  document.body.style.position='relative'; document.body.style.height='1350px'; document.body.appendChild(d);
  let z=62; while(z>44&&d.offsetHeight>240)d.style.fontSize=(z-=2)+'px';
 }
 return !!(slot||img);}"""


def _browser(p):
    try:
        return p.chromium.launch()
    except Exception:                       # no Playwright browser on this computer: use Microsoft Edge
        return p.chromium.launch(channel="msedge")


def _font_links(head: str) -> str:
    """Local copies (npm @fontsource) of the Google fonts a slide asks for."""
    links = ""
    for fam, spec in re.findall(r"family=([A-Za-z0-9+]+)(?::([^&\"]*))?", head):
        slug = fam.lower().replace("+", "-")
        pkg = os.path.join(FONTS, "node_modules", "@fontsource", slug)
        if not os.path.isdir(pkg):
            os.makedirs(FONTS, exist_ok=True)
            subprocess.run([shutil.which("npm") or "npm", "i", "--silent", "--no-audit", "--prefix", FONTS, f"@fontsource/{slug}"], check=True)
        for w in sorted(set(re.findall(r"\b([1-9]00)\b", spec)) or {"400"}):
            for f in (f"{w}.css", f"{w}-italic.css"):
                if os.path.exists(os.path.join(pkg, f)):
                    links += f'<link rel="stylesheet" href="{Path(pkg, f).as_uri()}">'
    return links


def _notes(canvas: dict) -> dict:
    """NO. -> kind and titles, from the title notes above each row of the canvas."""
    out = {}
    for n in canvas.get("notes", {}).values():
        m = re.match(r"NO\.(\d+)\s*(.*)", n.get("text", ""))
        if not m:
            continue
        no, rest = m[1], re.sub(r"\s+—\s.*$", "", m[2]).lstrip("· ")
        kind = next((v for k, v in KINDS.items() if rest.lower().startswith(k)), "ideas")
        rest = re.sub(r"^(?:%s)\s*·\s*" % "|".join(KINDS), "", rest, flags=re.I).split(" · ")[0]
        t = re.match(rf"(.*[{CJK}」？！])\s*(.*)", rest)
        out[no] = {"kind": kind, "title_zh": (t[1] if t else rest).strip(), "title_en": (t[2] if t else "").strip()}
    return out


def _read_slides(folder: str) -> dict:
    """NO. -> {slide number: html}"""
    out: dict[str, dict[int, str]] = {}
    for f in glob.glob(os.path.join(folder, "**", "*.html"), recursive=True):
        h = open(f, encoding="utf-8").read()
        body = re.search(r"</helmet>(.*?)</x-dc>", h, re.S)
        if not body:
            continue
        no = re.search(r"^n(\d{3})-", os.path.basename(f)) or re.search(r"NO\.(\d+)", h) or re.search(r"<title>(\d+)", h)
        text = re.sub(r"<[^>]+>", " ", body[1])
        n = (re.search(r"^n\d+-(\d+)\.", os.path.basename(f)) or re.search(r"P\.0(\d)", text)
             or re.search(r"\b(\d{1,2})\s*/\s*\d{1,2}\b", text))
        if no and n and (int(n[1]) == 1 or not ASKS.search(body[1])):
            out.setdefault(no[1], {})[int(n[1])] = h
    return out


def do_import(folder: str, canvas_file: str, day: str) -> None:
    from playwright.sync_api import sync_playwright
    from PIL import Image
    info, slides = _notes(json.load(open(canvas_file, encoding="utf-8"))), _read_slides(folder)
    have = {i["no"] for i in json.load(open(BANK, encoding="utf-8"))} if os.path.exists(BANK) else set()
    draft = json.load(open(DRAFT, encoding="utf-8")) if os.path.exists(DRAFT) else []
    draft = [d for d in draft if d["no"] not in slides or d["no"] not in info]
    with sync_playwright() as p:
        b = _browser(p)
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for no in sorted(slides):
            if no in have or no not in info:
                print(f"  NO.{no}: skipped ({'already on the site' if no in have else 'no title note'})")
                continue
            out = os.path.join(HERE, "ideas", no)
            os.makedirs(out, exist_ok=True)
            alt, found = [], {}
            for n in sorted(k for k in slides[no] if k > 1):
                h = slides[no][n]
                tmp = os.path.join(FONTS, f"slide-{os.getpid()}.html")
                page = _page(h)
                open(tmp, "w", encoding="utf-8").write(page)
                pg.goto(Path(tmp).as_uri())
                pg.evaluate("document.fonts.ready.then(()=>1)")
                d = pg.evaluate(COLLECT)
                if d["over"]:
                    print(f"  NO.{no} slide {n}: something runs past the edge, look at it")
                pg.screenshot(path=tmp + ".png")
                Image.open(tmp + ".png").convert("RGB").resize((864, 1080), Image.LANCZOS).save(
                    os.path.join(out, f"{len(alt) + 1}.webp"), quality=82, method=6)
                alt.append(" / ".join(d["text"]))
                for en, zh in d["phrases"]:
                    found.setdefault(en.strip(" ,").lower(), (en.strip(" ,"), zh.strip()))
            sents = [s.strip(" “”\"") for a in alt for t in a.split(" / ") if not re.search(f"[{CJK}]", t)
                     for s in re.split(r"(?<=[.!?])[”\"]?\s+", t)]
            for k in [k for k in found if k + " …" in found or k + "…" in found]:
                del found[k]
            phrases = [{"en": en, "zh": zh, "sample": next((s for s in sents if k in s.lower() and len(s.split()) >= 6), "")}
                       for k, (en, zh) in found.items()]
            draft.append({"id": f"i{no}", "no": no, **info[no], "category": "", "cover_en": "", "cover_hl": [], "date": day, "slides": len(alt),
                          "phrases": phrases, "text": alt})
            print(f"  NO.{no}: {info[no]['title_zh']} | {info[no]['title_en']} | {len(alt)} slides, {len(phrases)} phrases")
        b.close()
    json.dump(draft, open(DRAFT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def _page(h: str) -> str:
    """A slide as a plain page that opens without the canvas."""
    head = re.search(r"<helmet>(.*?)</helmet>", h, re.S)[1]
    body = re.sub(r"<script.*?</script>", "", re.search(r"</helmet>(.*?)</x-dc>", h, re.S)[1], flags=re.S)
    for a, z in SWAPS:
        body = re.sub(a, z, body)
    links = _font_links(head)
    head = re.sub(r"<link[^>]*>", "", head)
    return f'<!doctype html><html lang="zh-Hant"><meta charset="utf-8">{links}<style>body{{margin:0}}</style>{head}{body}'


def do_covers(folder: str) -> None:
    from playwright.sync_api import sync_playwright
    from PIL import Image
    slides, items = _read_slides(folder), []
    for f in (DRAFT, BANK):
        if os.path.exists(f):
            items += json.load(open(f, encoding="utf-8"))
    with sync_playwright() as p:
        pg = _browser(p).new_page(viewport={"width": 1080, "height": 1350})
        for i in items:
            h = slides.get(i["no"], {}).get(1)
            if not h or not i.get("cover_en"):
                continue

            def picture(m):
                hit = glob.glob(os.path.join(os.path.abspath(folder), "**", re.search(r"/_blob/(\w+)", m[0])[1] + ".*"), recursive=True)
                if hit:
                    return re.sub(r"/_blob/\w+", Path(hit[0]).as_uri(), m[0])
                return '<div data-picture-slot style="margin-top:26px;width:100%;height:500px;box-sizing:border-box;display:flex;align-items:center;background:rgba(127,127,127,.18)"></div>'

            tmp = os.path.join(FONTS, f"slide-{os.getpid()}.html")
            page = re.sub(r"<img[^>]*/_blob/\w+[^>]*>", picture, _page(h))
            own = glob.glob(os.path.join(os.path.abspath(folder), f"cover-{i['no']}.*"))
            if own:         # a picture for a cover that still has its empty "Cover picture" space
                page = re.sub(r'<div data-picture-slot[^>]*?height: (\d+)px[^>]*>[^<]*</div>',
                              lambda m: f'<img src="{Path(own[0]).as_uri()}" style="display:block;margin-top:1px;width:100%;height:{m[1]}px;object-fit:cover">', page)
            open(tmp, "w", encoding="utf-8").write(page)
            pg.goto(Path(tmp).as_uri())
            pg.evaluate("document.fonts.ready.then(()=>1)")
            ok = pg.evaluate(COVER, [i["cover_en"], i.get("cover_hl", [])])
            pg.wait_for_timeout(150)
            pg.screenshot(path=tmp + ".png")
            out = os.path.join(HERE, "ideas", i["no"])
            os.makedirs(out, exist_ok=True)
            Image.open(tmp + ".png").convert("RGB").resize((864, 1080), Image.LANCZOS).save(os.path.join(out, "cover.webp"), quality=84, method=6)
            print(f"  NO.{i['no']}: cover{'' if ok else ' (no picture space found, look at it)'}")


def do_publish() -> None:
    from check_data import POLITICAL, UNSUITABLE, TOPICS
    draft, review = (json.load(open(f, encoding="utf-8")) for f in (DRAFT, REVIEW))
    verdict = {r["no"]: r for r in review}
    bank = json.load(open(BANK, encoding="utf-8")) if os.path.exists(BANK) else []
    have = {i["no"] for i in bank}
    for d in draft:
        r, why = verdict.get(d["no"]), ""
        words = " ".join(d["text"] + [d["title_zh"], d["title_en"]])
        if not r:
            why = "no checker verdict"
        elif r.get("score", 0) < 4 or r.get("political") or r.get("inappropriate") or r.get("mistakes"):
            why = f"checker: {r.get('score')} {r.get('mistakes') or r.get('reason', '')}"
        elif r.get("cover_ok") is not True:
            why = "checker has not passed the English cover line (cover_ok)"
        elif d.get("category") not in TOPICS and d["kind"] in ("ideas", "phrases", "examples"):
            why = "needs a category"
        elif not d.get("cover_en") or not all(k.lower() in d["cover_en"].lower() for k in d.get("cover_hl") or ["\0"]):
            why = "needs an English cover line with its key phrase"
        elif not os.path.exists(os.path.join(HERE, "ideas", d["no"], "cover.webp")):
            why = "needs its cover (--covers)"
        elif d["no"] in have:
            why = "already on the site"
        else:
            m = POLITICAL.search(words) or UNSUITABLE.search(words)
            why = f"wording: {m[0]}" if m else ""
        if why:
            print(f"  ✗ NO.{d['no']} {d['title_en']}: {why}")
            continue
        if r.get("phrases"):
            d["phrases"] = r["phrases"]          # the checker's tidied list
        bank.append(d)
        print(f"  ✓ NO.{d['no']} {d['title_en']}")
    json.dump(bank, open(BANK, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    keep = {i["no"] for i in bank}
    for f in glob.glob(os.path.join(HERE, "ideas", "*")):      # pictures of anything not published stay off the site
        if os.path.basename(f) not in keep:
            shutil.rmtree(f)
    os.remove(DRAFT)
    os.remove(REVIEW)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--import"] and len(sys.argv) > 3:
        do_import(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else date.today().isoformat())
    elif sys.argv[1:2] == ["--covers"] and len(sys.argv) == 3:
        do_covers(sys.argv[2])
    elif sys.argv[1:] == ["--publish"]:
        do_publish()
    else:
        print(__doc__)
