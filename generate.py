#!/usr/bin/env python3
"""
HKDSE Daily Brief Generator
════════════════════════════
Self-updating daily news website for HKDSE English Paper 2 students.

Setup:
    pip install anthropic requests beautifulsoup4
    export ANTHROPIC_API_KEY=sk-ant-...

Run:
    python generate.py

Output:
    index.html  ← open in browser or deploy to GitHub Pages

For GitHub Actions automation, see .github/workflows/daily.yml
"""

import os
import time
import sys
import json
import re
import requests
from datetime import date, datetime
from bs4 import BeautifulSoup
import anthropic

# ── CONFIG ────────────────────────────────────────────────────────────────────

OUTPUT_FILE = "index.html"
MODEL       = "claude-opus-4-6"

# HKDSE English Language Paper 2 dates.
# Update yearly from: https://www.hkeaa.edu.hk/en/HKDSE/exam_schedule/
# The script will also search for the current/next year's date automatically.
KNOWN_EXAM_DATES: dict[int, date] = {
    2024: date(2024, 4, 24),
    2025: date(2025, 4, 24),
    2026: date(2026, 4, 23),
    2027: date(2027, 4, 22),  # estimated — update when HKEAA publishes
}

# ── EXAM DATE HELPERS ─────────────────────────────────────────────────────────

def get_next_exam_date() -> tuple[date, int, bool]:
    """
    Returns (exam_date, year, is_estimated).
    Finds the next upcoming HKDSE English Paper 2 date.
    """
    today = date.today()
    for year in sorted(KNOWN_EXAM_DATES):
        d = KNOWN_EXAM_DATES[year]
        if d >= today:
            return d, year, False
    # Past all known dates — estimate April 22 of next year
    next_year = today.year + 1
    return date(next_year, 4, 22), next_year, True


# ── IMAGE FETCH ───────────────────────────────────────────────────────────────

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


def fetch_og_image(url: str, timeout: int = 7) -> str | None:
    """Fetch og:image (or twitter:image) meta tag from an article URL."""
    if not url or not url.startswith("http"):
        return None
    try:
        resp = requests.get(url, headers=_HEADERS, timeout=timeout, allow_redirects=True)
        soup = BeautifulSoup(resp.text, "html.parser")
        for prop in ("og:image", "og:image:secure_url"):
            tag = soup.find("meta", property=prop)
            if tag and tag.get("content", "").startswith("http"):
                return tag["content"]
        for name in ("twitter:image", "twitter:image:src"):
            tag = soup.find("meta", attrs={"name": name})
            if tag and tag.get("content", "").startswith("http"):
                return tag["content"]
    except Exception:
        pass
    return None


# ── CONTENT GENERATION PROMPT ─────────────────────────────────────────────────

GENERATION_PROMPT = """\
You are generating content for the HKDSE Daily Brief — a daily English learning resource
for Hong Kong secondary school students preparing for HKDSE Paper 2 (Writing).
Today is {today}.

══ STEP 1a — SEARCH INSTAGRAM ACCOUNTS (OPTIONAL, 0–1 ARTICLE) ══════════════
Optionally search for ONE recent post from either of these two Instagram accounts.
The posts are written in Traditional Chinese — you must translate them into English.

  • hk01news  → search: "hk01news instagram" OR "HK01 新聞 site:instagram.com" OR "hk01.com news today"
  • hk01education → search: "hk01education instagram" OR "HK01 教育 site:instagram.com" OR "hk01.com education today"

If you find a post within the past 48 hours:
  1. Identify the Chinese news story or topic
  2. Find the full original article on hk01.com if possible
  3. Translate the headline and key facts into English
  4. Use this as one article entry with source_name: "HK01 News" or "HK01 Education"

Include AT MOST 1 story from these accounts. If no recent post is found, skip entirely.
The total article count is 4 per day: 0–1 from HK01, 3 from English sources.

══ STEP 1b — SEARCH FOR ENGLISH-SOURCE NEWS (EXACTLY 3 ARTICLES) ════════════
Use web_search to find exactly 3 real, current news articles published in the past 24–48 hours
from English-language sources (in addition to any HK01 article), for a TOTAL of 4 articles. Try:
  • "Hong Kong news today"
  • "Hong Kong education technology 2026"
  • "Hong Kong environment policy 2026"
  • "Hong Kong social issues today"
  • "Hong Kong pop culture trend"
  • "Hong Kong economy inflation 2026"
  • "Hong Kong public health 2026"
  • "Hong Kong housing urban development 2026"
  • "Hong Kong global affairs 2026"
  • "Hong Kong career jobs youth 2026"
  • "Hong Kong law crime 2026"
  • "Hong Kong sports achievement 2026"
  • "Hong Kong arts culture 2026"
  • "Hong Kong media journalism 2026"
  • "Hong Kong family elderly 2026"

Prefer English sources ONLY here: South China Morning Post, RTHK, The Standard, Mingpao English.
Aim for variety — do not repeat the same topic as the HK01 articles above.
Topics to cover (pick varied topics each day, ensure no two articles share the same category):
  • School life, education policy, student wellbeing, learning
  • Technology, AI, social media, digital life
  • Pop culture (K-pop, C-pop, entertainment, gaming, fashion)
  • HK culture & tradition (heritage, festivals, identity, food culture)
  • Social trends & issues (mental health, youth, inequality, consumer behaviour)
  • Environment (climate, pollution, sustainability, green policy)
  • Economy & finance (inflation, cost of living, job market, business)
  • Health & medicine (public health, mental health, medical innovation, wellbeing)
  • Global affairs & geopolitics (international relations, trade, diplomacy)
  • Urban development & housing (smart city, infrastructure, transport, property)
  • Law, justice & ethics (crime trends, legal reform, social justice, rights)
  • Career & future of work (employment, skills gap, AI in workplace, entrepreneurship)
  • Sports & fitness (HK athletes, youth sport, wellness trends)
  • Arts, media & journalism (film, music, publishing, press freedom)
  • Family & society (elderly care, parenting, gender, community)

══ STEP 2 — SEARCH FOR SOCIAL MEDIA TRENDS ═══════════════════════════════════
Use web_search to find 1–2 current Hong Kong social media trends. Try:
  • "Hong Kong TikTok trend 2026"
  • "viral Hong Kong social media today"
  • "trending Hong Kong Instagram 2026"
  • "Hong Kong youth trend 2026"

Examples of good trends: blind box collecting, viral food trends, new K-pop/C-pop moments,
viral challenges, new consumer product waves, gaming trends, fashion trends.

══ STEP 3 — SEARCH FOR HKDSE EXAM DATE ═══════════════════════════════════════
Search: "HKDSE {next_year} English Language exam date timetable site:hkeaa.edu.hk"
and also: "HKDSE {next_year} exam timetable English Paper 2"
If you find a confirmed date for Paper 2 (Writing), include it. Otherwise return null.

══ OUTPUT FORMAT ══════════════════════════════════════════════════════════════
Return ONLY a valid JSON object. No markdown fences. No explanation. Just JSON.

{{
  "exam_date": "YYYY-MM-DD or null",
  "articles": [
    {{
      "source_name": "HK01 News",
      "source_url": "https://www.hk01.com/...",
      "published_date": "9 June 2026",
      "headline": "English translation of the Chinese headline",
      "category": "tech",
      "summary_html": "...(see writing rules below)...",
      "vocab": [
        {{
          "phrase": "uncritical reliance on",
          "zh": "不加批判地依賴……",
          "sample": "Students must guard against uncritical reliance on social media for news."
        }}
      ],
      "phrases": [
        {{"en": "uncritical reliance", "zh": "不加批判的依賴", "sample": "An uncritical reliance on technology may undermine students' independent thinking skills."}},
        {{"en": "alleviate pressure", "zh": "減輕壓力", "sample": "Policymakers must introduce measures to alleviate pressure on young people in a highly competitive society."}}
      ],
      "writing_angles": [
        {{
          "label": "Psychological dimension",
          "zh_label": "心理層面",
          "text": "The <span class=\"bw\">compulsive need<span class=\"tip\"><span class=\"tip-en\">an irresistible urge driven by anxiety or habit</span><span class=\"tip-zh\">強迫性需求</span></span></span> to stay informed may trigger <span class=\"bw\">information overload<span class=\"tip\"><span class=\"tip-en\">the state of being overwhelmed by excessive data</span><span class=\"tip-zh\">資訊過載</span></span></span>, paradoxically reducing critical engagement and increasing anxiety among young readers."
        }},
        {{
          "label": "Sociological dimension",
          "zh_label": "社會學層面",
          "text": "<span class=\"bw\">Peer influence<span class=\"tip\"><span class=\"tip-en\">pressure from people of the same age group</span><span class=\"tip-zh\">同儕影響</span></span></span> and the desire for <span class=\"bw\">social validation<span class=\"tip\"><span class=\"tip-en\">approval and acceptance from others</span><span class=\"tip-zh\">社會認同</span></span></span> drive conformist behaviour, as individuals adopt attitudes and habits primarily to align with the dominant norms of their social circle."
        }},
        {{
          "label": "Economic dimension",
          "zh_label": "經濟層面",
          "text": "The <span class=\"bw\">commodification<span class=\"tip\"><span class=\"tip-en\">the process of turning something into a product to be bought and sold</span><span class=\"tip-zh\">商品化</span></span></span> of attention has created a system in which <span class=\"bw\">vested commercial interests<span class=\"tip\"><span class=\"tip-en\">businesses with a financial stake in influencing behaviour</span><span class=\"tip-zh\">既得商業利益</span></span></span> profit from prolonged engagement, often at the expense of users' wellbeing."
        }},
        {{
          "label": "Policy dimension",
          "zh_label": "政策層面",
          "text": "In the absence of <span class=\"bw\">regulatory oversight<span class=\"tip\"><span class=\"tip-en\">government supervision to ensure rules are followed</span><span class=\"tip-zh\">監管</span></span></span>, <span class=\"bw\">self-regulatory mechanisms<span class=\"tip\"><span class=\"tip-en\">voluntary rules set by an industry to govern itself</span><span class=\"tip-zh\">自我監管機制</span></span></span> have proven inadequate to protect vulnerable groups, making binding legislation an urgent necessity."
        }}
      ]
    }}
  ],
  "trends": [
    {{
      "platforms": ["tiktok", "ig"],
      "headline": "🎁 The Blind Box Craze Sweeps Hong Kong",
      "summary_html": "...(see writing rules below)...",
      "causes": [
        {{"label": "Dopamine and uncertainty", "text": "The random outcome activates the brain's reward system..."}}
      ]
    }}
  ]
}}

══ TRANSLATION RULES (for HK01 / Chinese-source articles) ════════════════════
When an article originates from hk01news or hk01education (or any Chinese-language source):
  • Translate the headline into natural, idiomatic English (not word-for-word)
  • Write the summary_html entirely in English — no Chinese in the body text
  • The vocab zh field and phrases zh field should still be Traditional Chinese as normal
  • The English summary must be original prose, not a translation dump —
    write it as a HKDSE Paper 2 model paragraph from the start

══ WRITING RULES ══════════════════════════════════════════════════════════════

summary_html for articles (150–220 words):
- Formal HKDSE Paper 2 essay style: complex sentences, hedging, discourse markers
- Use: "It is widely argued that…", "Critics contend that…", "Nevertheless,",
  "By the same token,", "One cannot deny that…", "It is worth noting that…"
- Bold 6–10 key phrases using EXACTLY this span structure (no IPA pronunciation anywhere):
    <span class="bw">key phrase<span class="tip"><span class="tip-en">English definition</span><span class="tip-zh">釋義（繁體）</span></span></span>
- Surround paragraphs with <p> tags

summary_html for articles (250–300 words, MINIMUM 120 words):
- Each article must have at least 120 words. Target 250 words average.
- Use at least 3–4 paragraphs for full development

summary_html for trends (100–150 words):
- Same tooltip format as above

vocab: 10–12 items per article
- phrase: the English phrase (DO NOT number them)
- zh: Traditional Chinese characters only — no romanisation, no pronunciation
- sample: full HKDSE-quality sentence using the phrase in a meaningful, exam-relevant context

phrases: 10–15 rows for quick-reference table
- en: English phrase or expression
- zh: Traditional Chinese only — no romanisation, no pronunciation
- sample: one DSE-style sentence demonstrating the phrase in context

causes: 4–5 items per trend
- label: short title
- text: 1–2 sentences as HKDSE writing angle (sociological, psychological, economic, technological)

writing_angles: 4–5 items per article (REQUIRED for every article)
- label: short angle title in English (e.g. "Psychological dimension", "Economic dimension")
- zh_label: Traditional Chinese translation of the label (e.g. "心理層面", "經濟層面")
- text: 2–3 sentences of DSE-quality analytical writing on this angle. Use the SAME tooltip span
  format as summary_html to bold 2–4 key analytical terms:
    <span class="bw">key term<span class="tip"><span class="tip-en">English definition</span><span class="tip-zh">繁體中文釋義</span></span></span>
  Cover a mix of: psychological / sociological / economic / political / technological / ethical / cultural angles.
  Each angle must be a distinct analytical lens — no overlap between angles.

category: one of tech / school / env / hk / pop / social / econ / health / global / urban / law / career / sports / arts / family
  (space-separated if multiple, e.g. "tech school")
platforms: array of: tiktok / ig / threads / fb
"""


# ── CONTENT GENERATION ───────────────────────────────────────────────────────

def generate_content() -> dict:
    """Call Claude with web search to generate today's HKDSE content."""
    client = anthropic.Anthropic()

    try:
        tz = __import__("zoneinfo").ZoneInfo("Asia/Hong_Kong")
    except ImportError:
        try:
            import pytz
            tz = pytz.timezone("Asia/Hong_Kong")
        except ImportError:
            tz = None

    now   = datetime.now(tz=tz) if tz else datetime.utcnow()
    today = now.strftime("%A, %d %B %Y")
    next_year = now.year + 1

    prompt = GENERATION_PROMPT.format(today=today, next_year=next_year)

    print("  🔍 Searching news and trends with Claude…")

    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        tools=[{"type": "web_search_20260209", "name": "web_search"}],
        messages=[{"role": "user", "content": prompt}],
    )

    # Extract final text block
    raw = ""
    for block in response.content:
        if hasattr(block, "text") and block.text:
            raw += block.text

    # Strip markdown code fences if present
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*\n?", "", raw, flags=re.MULTILINE)
    raw = re.sub(r"\n?```\s*$",          "", raw, flags=re.MULTILINE)
    raw = raw.strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Try to pull JSON out of any surrounding text
        m = re.search(r"\{[\s\S]+\}", raw)
        if m:
            return json.loads(m.group())
        print("⚠  Could not parse JSON. Raw response:")
        print(raw[:800])
        sys.exit(1)


# ── HTML BUILDING ─────────────────────────────────────────────────────────────
# Everything below this line controls the page appearance only.
# The API / generation logic above is unchanged.

_TAG_META = {
    "tech":   ("tag-tech",   "Technology"),
    "school": ("tag-school", "School Life"),
    "env":    ("tag-env",    "Environment"),
    "hk":     ("tag-hk",    "HK Culture"),
    "pop":    ("tag-pop",    "Pop Culture"),
    "social": ("tag-social", "Social Trends"),
    "econ":   ("tag-econ",  "Economy"),
    "health": ("tag-health", "Health"),
    "global": ("tag-global", "Global Affairs"),
    "urban":  ("tag-urban",  "Urban Dev"),
    "law":    ("tag-law",   "Law & Justice"),
    "career": ("tag-career", "Career"),
    "sports": ("tag-sports", "Sports"),
    "arts":   ("tag-arts",  "Arts & Media"),
    "family": ("tag-family", "Family & Society"),
}

_PLATFORM_META = {
    "tiktok":  ("pt-tiktok",  "TikTok"),
    "ig":      ("pt-ig",      "Instagram"),
    "threads": ("pt-threads", "Threads"),
    "fb":      ("pt-fb",      "Facebook"),
    "xhs":     ("",           "Xiaohongshu"),
    "x":       ("",           "X"),
    "youtube": ("",           "YouTube"),
}

def _first_cat(article: dict) -> str:
    cats = (article.get("category") or "social").split()
    return cats[0] if cats else "social"


def _causes_html(causes: list[dict]) -> str:
    """DSE writing angles: English label + text with 🔊, Chinese translation underneath."""
    items = ""
    for c in causes:
        label, text = c.get("label", ""), c.get("text", "")
        lzh, tzh = c.get("label_zh", ""), c.get("text_zh", "")
        items += f"""
          <li class="angle">
            <div class="angle-head"><strong>{label}</strong>
              {_say_btn(label + '. ' + text)}
              {f'<span class="angle-zh-label">{lzh}</span>' if lzh else ''}</div>
            <div class="angle-text">{text}</div>
            {f'<div class="angle-zh" lang="zh-Hant">{tzh}</div>' if tzh else ''}
          </li>"""
    return f"""
        <div class="causes-block">
          <h2 class="causes-title">DSE writing angles 寫作角度</h2>
          <ul class="causes-list">{items}</ul>
        </div>"""


def _actions_html(uid: str) -> str:
    """Print / share buttons shown at the bottom of each article."""
    return f"""
      <div class="article-actions">
        <button class="act-btn" onclick="printArticle('{uid}', 'both')">{_ico('print')}Print</button>
        <button class="act-btn" onclick="listenArticle('{uid}', this)">{_ico('sound')}<span>Listen</span></button>
        <button class="act-btn act-share" onclick="shareArticle('{uid}')">{_ico('share')}Share</button>
      </div>"""


def _nice_date(iso: str) -> str:
    try:
        return date.fromisoformat(iso).strftime("%-d %b %Y") if os.name != "nt" else date.fromisoformat(iso).strftime("%#d %b %Y")
    except (ValueError, TypeError):
        return iso or ""


def _number_marks(html: str, cls: str) -> str:
    """<span class="bw"> → <span class="bw" data-k="1">, in order of appearance."""
    n = 0
    def tag(_m):
        nonlocal n
        n += 1
        return f'<span class="{cls}" data-k="{n}">'
    return re.sub(rf'<span class=(?:\\?)"{cls}(?:\\?)">', tag, html or "")


def _bilingual_html(en_html: str, zh_html: str, en_cls: str = "news-body") -> str:
    """English article on the left, Traditional Chinese translation on the right.
    The Nth highlighted English phrase (.bw) is paired with the Nth Chinese one (.bwz)."""
    en_html = _number_marks(en_html, "bw")
    zh_html = _number_marks(zh_html, "bwz")
    if not zh_html:
        return f'<div class="{en_cls}">{en_html}</div>'
    return f"""
      <div class="bi-grid">
        <div class="bi-col bi-en {en_cls}"><div class="bi-label">English</div>{en_html}</div>
        <div class="bi-col bi-zh" lang="zh-Hant"><div class="bi-label">中文翻譯</div>{zh_html}</div>
      </div>"""


def _speak(text: str) -> str:
    """Make text safe inside onclick="speak('…')"."""
    import html as _h
    return _h.escape((text or "").replace("\\", "\\\\").replace("'", "\\'"), quote=False).replace('"', "&quot;")


def _ico(name: str) -> str:
    """Line icon from the sprite in HTML_TEMPLATE."""
    return f'<svg class="ico" aria-hidden="true"><use href="#i-{name}"/></svg>'


def _say_btn(text: str, cls: str = "speak-btn") -> str:
    return f'<button class="mini {cls}" onclick="speak(\'{_speak(text)}\')" aria-label="Listen" title="Listen">{_ico("sound")}</button>'


def _save_btn(phrase: str, zh: str, sample: str, cls: str = "save-vocab-btn") -> str:
    return (f'<button class="mini {cls}" title="Save to My Words" aria-label="Save to My Words" '
            f'onclick="saveVocab(\'{_speak(phrase)}\',\'{_speak(zh)}\',\'{_speak(sample)}\',this)">{_ico("save")}</button>')


_EMOJI = re.compile("(?:[0-9#*]\ufe0f?\u20e3|[\U0001F000-\U0001FAFF\u2190-\u21ff\u2300-\u27bf\u2b00-\u2bff\ufe0f\u200d\U000E0020-\U000E007F])+")


def _strip_emoji(text: str) -> str:
    """Trend headlines are written as "emoji + headline"; the page shows only the words."""
    return " ".join(_EMOJI.sub(" ", text or "").split())


def _study_notes_html(article: dict, uid: str) -> str:
    """Study notes: vocabulary, phrases, writing angles, personal notes."""
    vocab_html = "".join(f"""
        <div class="vocab-item">
          <div class="vocab-phrase"><span>{v.get("phrase", "")}</span>{_say_btn(v.get("phrase", ""))}{_save_btn(v.get("phrase", ""), v.get("zh", ""), v.get("sample", ""))}</div>
          <div class="vocab-zh" lang="zh-Hant">{v.get("zh", "")}</div>
          <div class="vocab-sample">{v.get("sample", "")}</div>
        </div>""" for v in article.get("vocab", []))

    rows_html = "".join(f"""
        <tr>
          <td class="en-col"><span>{p.get("en", "")}</span><span class="en-tools">{_say_btn(p.get("en", ""), "speak-btn-sm")}{_save_btn(p.get("en", ""), p.get("zh", ""), p.get("sample", ""), "save-vocab-btn-sm")}</span></td>
          <td class="zh-col" lang="zh-Hant">{p.get("zh", "")}</td>
          <td class="sample-col">{p.get("sample", "")}</td>
        </tr>""" for p in article.get("phrases", []))

    angles_block = ""
    if article.get("writing_angles"):
        items = "".join(f"""
        <li class="writing-angle-item">
          <div class="writing-angle-header">
            <span class="writing-angle-label">{x.get("label", "")}</span>
            <span class="writing-angle-zh">{x.get("zh_label", "")}</span>
            {_save_btn(x.get("label", ""), x.get("zh_label", ""), re.sub(r"<[^>]+>", "", x.get("text", ""))[:300], "save-vocab-btn-sm")}
          </div>
          <div class="writing-angle-text">{x.get("text", "")}</div>
        </li>""" for x in article["writing_angles"])
        angles_block = f'<h2 class="vocab-section-label">DSE writing angles</h2><ul class="writing-angles-list">{items}</ul>'

    note_key = article.get("id") or uid
    return f"""
    <div class="study-drawer" id="drawer-{uid}">
      {f'<h2 class="vocab-section-label">Key vocabulary</h2><div class="vocab-grid">{vocab_html}</div>' if vocab_html else ''}
      {f"""<h2 class="vocab-section-label">Phrases for Paper 2</h2>
      <table class="phrase-table">
        <thead><tr><th>Phrase / Expression</th><th>釋義</th><th>DSE Sample Sentence</th></tr></thead>
        <tbody>{rows_html}</tbody>
      </table>""" if rows_html else ''}{angles_block}
      <div class="article-note-section" data-note="{note_key}">
        <div class="note-label">My notes</div>
        <p class="note-login-hint">
          <button onclick="signInWithGoogle()">Sign in with Google</button> to save your own notes on this article.
        </p>
        <textarea class="note-textarea" aria-label="My notes" placeholder="Essay ideas, words to remember…"></textarea>
        <div class="note-save-row">
          <button class="note-save-btn" onclick="saveNote('{note_key}', this)">Save note</button>
          <span class="note-status" role="status"></span>
        </div>
      </div>
    </div>"""


_FRAGMENTS: dict[str, str] = {}   # a/<id>.html files written next to index.html


def _excerpt(html: str, words: int = 38) -> str:
    text = re.sub(r"<span class=\"tip\">.*?</span></span>", "", html or "", flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+([,.;:!?])", r"\1", _strip_emoji(text))
    parts = text.split(" ")
    return " ".join(parts[:words]) + ("…" if len(parts) > words else "")


def build_trend_main_html(trends: list[dict]) -> str:
    """All social trends (shown when the Trending topic is open). Full text loads from a/<id>.html."""
    if not trends:
        return ""
    items = ""
    for t in trends:
        uid = t.get("id")
        _FRAGMENTS[uid] = (
            _bilingual_html(t.get("summary_html", ""), t.get("summary_zh_html", ""), "trend-body")
            + _causes_html(t.get("causes", []))
            + _study_notes_html(t, uid)
            + _actions_html(uid))
        plats = ", ".join(_PLATFORM_META.get(p, ("", p.title()))[1] for p in t.get("platforms", []))
        items += f"""
    <article class="story trend-main-item c-trend" data-cat="trends">
      <h3 class="story-t" id="hl-{uid}">{_open_link(uid, _strip_emoji(_plain(t.get('headline', ''))))}</h3>
      <p class="excerpt">{_excerpt(t.get('summary_html', ''), 26)}</p>
      <div class="meta" id="meta-{uid}"><span>{plats}</span><span>{_nice_date(t.get('date', ''))}</span></div>
      <div id="body-{uid}" data-src="a/{uid}.html" hidden></div>
    </article>"""
    return f"""<section class="mag-section topic-only">
      <div class="mag-head"><h2 class="mag-h2">Social trends</h2></div>
      <div class="trends-grid">{items}
      </div></section>"""


def build_countdown_widget_html(exam_date: date, is_estimated: bool) -> str:
    """Countdown as a right-sidebar widget."""
    date_iso = exam_date.isoformat()
    est_note = " (est.)" if is_estimated else ""
    return f"""
  <div class="countdown-widget">
    <span class="countdown-days" id="countdown-days">--</span>
    <div class="countdown-text"><span><span id="countdown-unit" style="display:inline">days</span> to Paper 2{est_note}. 加油！</span>
      <span class="countdown-date" id="exam-date-display"></span></div>
    <script>
    (function() {{
      var EXAM = new Date("{date_iso}T00:00:00+08:00");
      document.getElementById('exam-date-display').textContent =
        EXAM.toLocaleDateString('en-HK', {{month:'long', day:'numeric', year:'numeric', timeZone:'Asia/Hong_Kong'}});
      function tick() {{
        var diff = Math.ceil((EXAM - new Date()) / 86400000);
        var dEl = document.getElementById('countdown-days');
        var uEl = document.getElementById('countdown-unit');
        if (diff > 1)       {{ dEl.textContent = diff;    uEl.textContent = 'days'; }}
        else if (diff === 1){{ dEl.textContent = '1';     uEl.textContent = 'day'; }}
        else if (diff === 0){{ dEl.textContent = '0'; uEl.textContent = 'days'; }}
        else                {{ dEl.closest('.countdown-widget').hidden = true; }}
      }}
      tick(); setInterval(tick, 60000);
    }})();
    </script>
  </div>"""


# ── CSS ───────────────────────────────────────────────────────────────────────

CSS = """
    /* ══ HKDSE DAILY — design tokens ═══════════════════════════════════════
       The look: Hong Kong news-cover type on flat topic colours, and one
       highlighter that always means "this phrase is worth learning". */
    :root {
      --bg: #ffffff; --soft: #f1f3f9; --line: #dcdfea; --ink: #15172b; --sub: #3c4059; --muted: #5f6480;
      --brand: #2b4dff; --brand-ink: #ffffff; --brand-soft: #e7ebff;
      --hl: #ffe45c; --hl-ink: #15172b;
      --f-ui: 'Gabarito', 'Noto Sans HK', 'PingFang HK', 'Microsoft JhengHei', system-ui, sans-serif;
      --f-read: 'Atkinson Hyperlegible Next', 'Atkinson Hyperlegible', 'Noto Sans HK', 'PingFang HK', system-ui, sans-serif;
      --f-zh: 'Noto Sans HK', 'PingFang HK', 'Microsoft JhengHei', sans-serif;
      --out: cubic-bezier(0.23, 1, 0.32, 1); --drawer: cubic-bezier(0.32, 0.72, 0, 1);
      --gut: clamp(1rem, 3.2vw, 2rem); --r: 14px; --head: 64px;
      color-scheme: light;
    }
    @media (prefers-color-scheme: dark) {
      :root { --bg: #12131f; --soft: #1c1e2e; --line: #313449; --ink: #f3f4fb; --sub: #ced1e2; --muted: #a0a5bf;
              --brand: #92a4ff; --brand-ink: #12131f; --brand-soft: #262b4d; --hl: #f5d63d; color-scheme: dark; }
    }
    /* topic colours: field / type / marker / type on marker */
    .c-tech   { --c: #2b4dff; --cf: #fff;    --cm: #ffe45c; }
    .c-school { --c: #ffc93d; --cf: #15172b; --cm: #fff; }
    .c-env    { --c: #0f7a48; --cf: #fff;    --cm: #c8f169; }
    .c-hk     { --c: #d9272e; --cf: #fff;    --cm: #ffe45c; }
    .c-pop    { --c: #ff93c9; --cf: #15172b; --cm: #fff; }
    .c-social { --c: #6a3fd8; --cf: #fff;    --cm: #c8f169; }
    .c-econ   { --c: #0d4344; --cf: #fff;    --cm: #ffc93d; }
    .c-health { --c: #8ce3cf; --cf: #15172b; --cm: #fff; }
    .c-global { --c: #82c9ff; --cf: #15172b; --cm: #fff; }
    .c-urban  { --c: #ff8350; --cf: #15172b; --cm: #fff; }
    .c-law    { --c: #1d2454; --cf: #fff;    --cm: #ff9f7d; }
    .c-career { --c: #c9e265; --cf: #15172b; --cm: #fff; }
    .c-sports { --c: #ffb199; --cf: #15172b; --cm: #fff; }
    .c-arts   { --c: #a01c69; --cf: #fff;    --cm: #ffc4e2; }
    .c-family { --c: #ffdcb8; --cf: #15172b; --cm: #ff9763; }
    .c-trend  { --c: #15172b; --cf: #fff;    --cm: #ffe45c; }

    /* ── base ── */
    *, *::before, *::after { box-sizing: border-box; }
    html { -webkit-text-size-adjust: 100%; scrollbar-gutter: stable; overflow-x: hidden; }
    body { margin: 0; background: var(--bg); color: var(--ink); font: 400 1rem/1.5 var(--f-ui); overflow-x: clip;
           overflow-wrap: break-word; -webkit-font-smoothing: antialiased; -webkit-tap-highlight-color: transparent; }
    ::selection { background: var(--hl); color: var(--hl-ink); }
    h1, h2, h3, p, ul, ol { margin: 0; }
    ul, ol { padding: 0; list-style: none; }
    img { max-width: 100%; }
    a { color: inherit; }
    button { font: inherit; color: inherit; background: none; border: 0; padding: 0; cursor: pointer; touch-action: manipulation; }
    :focus-visible { outline: 3px solid var(--brand); outline-offset: 3px; border-radius: 4px; }
    [hidden] { display: none !important; }
    .ico { width: 1.25em; height: 1.25em; flex: none; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; vertical-align: -0.25em; }
    .wrap, .mag { width: 100%; max-width: 1240px; margin: 0 auto; padding-inline: max(var(--gut), env(safe-area-inset-left)); }

    /* buttons */
    .btn, .act-btn, .note-save-btn, .full-close-btn, .share-opt, .share-close, .see-all {
      display: inline-flex; align-items: center; justify-content: center; gap: 0.5rem; min-height: 44px; padding: 0.5rem 1.05rem;
      border-radius: 10px; font-weight: 600; font-size: 1rem; line-height: 1.2; text-decoration: none; background: var(--soft); color: var(--ink);
      transition: transform 160ms var(--out), background-color 160ms ease; }
    .btn:active, .act-btn:active, .note-save-btn:active, .full-close-btn:active, .share-opt:active, .share-close:active, .see-all:active,
    .topic-nav .line-stop:active, .tab:active, .mini:active { transform: scale(0.97); }
    .btn-main, .act-share, .note-save-btn, .share-native { background: var(--brand); color: var(--brand-ink); }
    .mini { display: inline-grid; place-items: center; width: 40px; height: 40px; border-radius: 10px; color: var(--muted); vertical-align: middle; flex: none;
            transition: transform 160ms var(--out), background-color 160ms ease, color 160ms ease; }
    .mini.saved { background: var(--hl); color: var(--hl-ink); }
    .mini.saved .ico { fill: currentColor; }
    @media (hover: hover) and (pointer: fine) {
      .btn:hover, .act-btn:hover, .full-close-btn:hover, .share-opt:hover, .share-close:hover, .see-all:hover { background: var(--line); }
      .btn-main:hover, .act-share:hover, .note-save-btn:hover, .share-native:hover { background: color-mix(in srgb, var(--brand) 86%, var(--ink)); }
      .mini:not(.saved):hover { background: var(--soft); color: var(--ink); }
    }

    /* ── header ── */
    .site-header { position: sticky; top: 0; z-index: 90; background: var(--bg); border-bottom: 1px solid var(--line); }
    .topbar-inner { display: flex; align-items: center; gap: 1rem; min-height: var(--head); }
    .logo { display: flex; align-items: baseline; gap: 0.5rem; font-weight: 800; font-size: 1.45rem; letter-spacing: -0.02em; text-decoration: none; white-space: nowrap; }
    .logo-zh { font: 700 0.9rem var(--f-zh); background: var(--hl); color: var(--hl-ink); padding: 0.1em 0.4em; border-radius: 4px; letter-spacing: 0; }
    .topbar-right { margin-left: auto; display: flex; align-items: center; gap: 0.5rem; }
    .topbar-date { color: var(--muted); font-size: 0.95rem; margin-right: 0.5rem; }
    .topbar-date strong { font-weight: 500; }
    .auth-user-pill { display: none; align-items: center; gap: 0.5rem; cursor: pointer; min-height: 44px; }
    .auth-avatar { width: 34px; height: 34px; border-radius: 50%; display: grid; place-items: center; background: var(--brand); color: var(--brand-ink); font-weight: 700; }
    .auth-user-name { max-width: 9rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .saved-count-badge:not(:empty) { background: var(--hl); color: var(--hl-ink); border-radius: 6px; padding: 0 0.4rem; font-size: 0.9rem; font-variant-numeric: tabular-nums; }

    /* theme row (laptop + tablet): as many topics as fit on one line, the rest under "More topics" */
    .themes { display: none; }
    .theme { display: inline-flex; align-items: center; gap: 0.45rem; min-height: 40px; padding: 0.3rem 0.7rem; border-radius: 10px; font-weight: 600; font-size: 1rem; white-space: nowrap; flex: none;
             transition: transform 160ms var(--out), background-color 160ms ease; }
    .theme[data-cat]:not([data-cat="all"])::before { content: ""; width: 0.75em; height: 0.75em; border-radius: 3px; background: var(--c); }
    .theme.active { background: var(--c, var(--ink)); color: var(--cf, var(--bg)); }
    .theme.active[data-cat]:not([data-cat="all"])::before { background: currentColor; }
    .theme:active { transform: scale(0.97); }
    .theme-more { margin-left: auto; background: var(--soft); }
    .theme-more.active { background: var(--brand-soft); color: var(--ink); }
    @media (hover: hover) and (pointer: fine) { .theme:not(.active):hover { background: var(--soft); } .theme-more:not(.active):hover { background: var(--line); } }
    @media (min-width: 641px) and (min-height: 500px) {
      :root { --head: 116px; }
      .topbar-inner { min-height: 62px; }
      .themes { display: flex; align-items: center; gap: 0.75rem; height: 53px; padding-bottom: 9px; }
      .theme-list { display: flex; flex-wrap: wrap; gap: 0 0.2rem; height: 44px; align-content: flex-start; align-items: center; overflow: clip; flex: 1; min-width: 0; margin-left: -0.7rem; }
      .theme-list .theme { min-height: 44px; }
      .theme-more { min-height: 44px; }
      #btn-topics { display: none; }
    }

    /* topics panel: drops out of the header, never scrolls sideways */
    .topic-nav { position: absolute; inset: 100% 0 auto; background: var(--bg); border-bottom: 1px solid var(--line); box-shadow: 0 18px 30px -18px rgba(21, 23, 43, 0.35);
                 max-height: calc(100dvh - var(--head)); overflow-y: auto; overscroll-behavior: contain;
                 visibility: hidden; opacity: 0; transform: translateY(-10px); transition: opacity 150ms var(--out), transform 150ms var(--out), visibility 0s 150ms; }
    .topic-nav.open { visibility: visible; opacity: 1; transform: none; transition: opacity 220ms var(--out), transform 220ms var(--out), visibility 0s; }
    .topic-inner { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 200px), 1fr)); gap: 0.5rem; padding-block: 1.1rem 1.4rem; }
    .line-stop { display: flex; align-items: center; gap: 0.65rem; min-height: 48px; padding: 0.4rem 0.75rem; border-radius: 10px; text-align: left; font-weight: 600; font-size: 1.05rem;
                 transition: transform 160ms var(--out), background-color 160ms ease; }
    .line-stop::before { content: ""; width: 22px; height: 22px; border-radius: 6px; background: var(--c, var(--ink)); flex: none; }
    .line-stop .n { margin-left: auto; font-weight: 500; font-size: 0.9rem; color: var(--muted); font-variant-numeric: tabular-nums; }
    .line-stop.active { background: var(--brand-soft); }
    @media (hover: hover) and (pointer: fine) { .line-stop:hover { background: var(--soft); } }

    /* ── cover tile: the article's own Chinese headline, set like a news cover ── */
    .tile { position: relative; display: block; container-type: inline-size; aspect-ratio: 4 / 3; border-radius: var(--r); overflow: hidden; background: var(--c); color: var(--cf); }
    .tile-type { position: absolute; inset: 0; display: flex; flex-direction: column; justify-content: center; padding: 6cqi 7cqi; font-family: var(--f-zh); }
    .tile-l { display: block; font-weight: 900; line-height: 1.22; white-space: nowrap; letter-spacing: -0.02em; font-size: min(21cqi, calc(86cqi / var(--n, 6))); }
    .tile-l mark { color: #15172b; background: var(--cm); padding: 0 0.06em; margin-inline: 0.04em; border-radius: 0.06em; }
    .tile-l mark:first-child { margin-left: -0.06em; }
    .tile-s { display: block; font-weight: 700; font-size: max(0.72rem, 5.4cqi); line-height: 1.35; margin-top: 4.5cqi; }
    .tile img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }

    /* story blocks share: tile, headline link that covers the block, one meta line */
    .story { position: relative; min-width: 0; }
    .story-t { font-weight: 700; line-height: 1.25; letter-spacing: -0.01em; text-wrap: pretty; }
    .story-t a { text-decoration: none; }
    .story-t a::after { content: ""; position: absolute; inset: 0; z-index: 1; }
    .story-t a:focus-visible { outline: 0; }
    .story:has(a:focus-visible) { outline: 3px solid var(--brand); outline-offset: 5px; border-radius: 6px; }
    @media (hover: hover) and (pointer: fine) {
      .story:hover .story-t a { text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 3px; }
    }
    .story .tile { transition: transform 200ms var(--out); }
    .story:active .tile { transform: scale(0.985); }
    .meta { display: flex; flex-wrap: wrap; align-items: center; gap: 0.15rem 0.9rem; color: var(--muted); font-size: 0.95rem; line-height: 1.4; }
    .topic { display: inline-flex; align-items: center; gap: 0.4rem; color: var(--ink); font-weight: 600; }
    .topic::before { content: ""; width: 0.75em; height: 0.75em; border-radius: 3px; background: var(--c); }
    .excerpt { font-family: var(--f-read); color: var(--sub); line-height: 1.6; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }

    /* ── home ── */
    .mag { padding-block: clamp(1rem, 2.4vw, 1.75rem) 4rem; }
    .mag-section { margin-top: clamp(2.75rem, 5vw, 4.25rem); }
    .mag-head { display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin-bottom: 1.1rem; }
    .mag-h2 { font-weight: 800; font-size: clamp(1.5rem, 2.6vw, 2rem); line-height: 1.15; letter-spacing: -0.02em; text-wrap: balance; }
    .today { display: grid; grid-template-columns: minmax(0, 1fr) minmax(280px, 340px); gap: clamp(1.25rem, 2.4vw, 2rem); }
    .lead { display: grid; grid-template-columns: minmax(0, 1.02fr) minmax(0, 1fr); border-radius: 20px; overflow: hidden; background: var(--c); color: var(--cf); }
    .lead .tile { border-radius: 0; aspect-ratio: auto; min-height: 430px; height: 100%; }
    .lead .tile-l mark { background: linear-gradient(var(--cm), var(--cm)) no-repeat 0 0 / 100% 100%; animation: swipe 700ms 180ms var(--out) backwards; }
    @keyframes swipe { from { background-size: 0% 100%; color: var(--cf); } }
    body.is-topic .lead .tile-l mark { animation: none; }
    .lead-text { display: flex; flex-direction: column; justify-content: center; gap: 1.1rem; padding: clamp(1.25rem, 2.6vw, 2.25rem); }
    .lead .story-t { font-weight: 800; font-size: clamp(1.7rem, 2.75vw, 2.5rem); line-height: 1.1; letter-spacing: -0.025em; text-wrap: balance; }
    .lead .excerpt { color: inherit; font-size: 1.08rem; }
    .lead .meta, .lead .topic { color: inherit; }
    .lead .topic::before { background: var(--cm); }
    .lead .btn { align-self: flex-start; background: var(--cf); color: var(--c); }
    .today-side { display: flex; flex-direction: column; gap: 1.25rem; }
    .also .story { display: grid; grid-template-columns: 104px minmax(0, 1fr); gap: 0.9rem; align-items: center; padding-block: 0.85rem; border-top: 1px solid var(--line); }
    .also .story:first-child { border-top: 0; padding-top: 0; }
    .also .tile { border-radius: 10px; aspect-ratio: 1; }
    .also .tile-s, .mag-list-item .tile-s { display: none; }
    .also .src { display: none; }
    .also .story-t { font-size: 1.08rem; margin-bottom: 0.3rem; }
    .countdown-widget { margin-top: auto; display: grid; grid-template-columns: auto minmax(0, 1fr); align-items: center; column-gap: 1rem; background: var(--hl); color: #15172b; border-radius: var(--r); padding: 0.9rem 1.15rem; }
    .countdown-days { font-weight: 800; font-size: 3.1rem; line-height: 1; letter-spacing: -0.04em; font-variant-numeric: tabular-nums; }
    .countdown-text { font-weight: 600; line-height: 1.35; }
    .countdown-text span { display: block; }
    .countdown-date { font-weight: 400; }

    .mag-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 2rem clamp(1rem, 2vw, 1.5rem); }
    .mag-card { display: flex; flex-direction: column; gap: 0.6rem; }
    .mag-card .story-t { font-size: 1.15rem; margin-top: 0.15rem; }
    .see-all { white-space: nowrap; }
    body:not(.is-topic) .lib .mag-card:nth-child(n+5) { display: none; }
    body:not(.is-topic) .topic-only, body.is-topic .home-only { display: none !important; }

    body.is-topic .mag { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 2rem clamp(1rem, 2vw, 1.5rem); align-items: start; }
    body.is-topic #topic-title, body.is-topic .mag-section.topic-only { grid-column: 1 / -1; margin-top: 0; }
    body.is-topic :is(.today, .today-side, .also, .mag-split, .mag-section:not(.topic-only), .mag-grid) { display: contents; }
    body.is-topic :is(.lead, .also .story, .mag-list-item) { display: flex; flex-direction: column; align-items: stretch; gap: 0.6rem; padding: 0; border: 0; border-radius: 0; background: none; color: var(--ink); overflow: visible; }
    body.is-topic :is(.lead, .also, .mag-list-item) .tile { aspect-ratio: 4 / 3; min-height: 0; height: auto; border-radius: var(--r); }
    body.is-topic .story .tile-s { display: block; }
    body.is-topic :is(.lead-text, .mag-list-text) { display: grid; gap: 0.6rem; padding: 0; }
    body.is-topic .mag-section:not(.topic-only) .story-t, body.is-topic .today .story-t { font-size: 1.15rem; font-weight: 700; line-height: 1.25; letter-spacing: -0.01em; text-wrap: pretty; }
    body.is-topic .lead .meta { color: var(--muted); } body.is-topic .lead .topic { color: var(--ink); } body.is-topic .lead .topic::before { background: var(--c); }
    body.is-topic :is(.lead, .mag-list-item) .excerpt, body.is-topic .lead .btn { display: none; }

    .mag-split { display: grid; grid-template-columns: minmax(0, 1fr) minmax(300px, 380px); gap: clamp(1.5rem, 4vw, 3.5rem); align-items: start; }
    .mag-list-item { display: grid; grid-template-columns: 190px minmax(0, 1fr); gap: 1.25rem; padding-block: 1.15rem; border-top: 1px solid var(--line); align-items: center; }
    .mag-head + .mag-list-item { border-top: 0; padding-top: 0; }
    .mag-list-text { display: grid; gap: 0.5rem; }
    .mag-list-item .story-t { font-size: 1.3rem; }
    .trending-box { background: var(--soft); border-radius: 20px; padding: 1.4rem 1.4rem 1.2rem; margin-top: clamp(2.75rem, 5vw, 4.25rem); position: sticky; top: calc(var(--head) + 1rem); }
    .trend-row { padding-block: 0.85rem; border-top: 1px solid var(--line); display: grid; gap: 0.25rem; }
    .trend-row:first-of-type { border-top: 0; }
    .trend-row .story-t { font-size: 1.1rem; }
    .trending-box .see-all { width: 100%; margin-top: 0.6rem; background: var(--bg); }
    .trends-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem; }
    .trend-main-item { background: var(--soft); border-radius: var(--r); padding: 1.25rem; display: grid; gap: 0.6rem; align-content: start; }
    .trend-main-item .story-t { font-size: 1.2rem; }

    /* ── footer ── */
    .mag-footer { background: var(--soft); padding-block: 2.5rem 3rem; color: var(--sub); }
    .mag-footer-inner { display: grid; grid-template-columns: 1.4fr 1fr; gap: 2rem; }
    .mag-footer p { max-width: 50ch; margin-top: 0.6rem; }
    .mag-footer-tips { display: grid; gap: 0.35rem; align-content: start; }
    .mag-footer-tips b { color: var(--ink); }
    .mag-footer-small { margin-top: 1.75rem; font-size: 0.95rem; color: var(--muted); }

    /* ── reading view ── */
    .full-overlay { position: fixed; inset: var(--head) 0 0; z-index: 80; background: var(--bg); overflow-y: auto; overflow-x: clip; overscroll-behavior: contain;
                    visibility: hidden; opacity: 0; transform: translateY(12px); transition: opacity 140ms var(--out), transform 140ms var(--out), visibility 0s 140ms; }
    .full-overlay.open { visibility: visible; opacity: 1; transform: none; transition: opacity 240ms var(--out), transform 240ms var(--out), visibility 0s; }
    .full-overlay-inner { max-width: 1120px; margin: 0 auto; padding: 0 var(--gut) 6rem; }
    .full-overlay-topbar { position: sticky; top: 0; z-index: 4; display: flex; align-items: center; justify-content: space-between; gap: 0.75rem; padding-block: 0.7rem; background: var(--bg); }
    .lang-switch { display: inline-flex; background: var(--soft); border-radius: 10px; padding: 3px; }
    .lang-switch button { min-height: 40px; padding: 0.3rem 0.95rem; border-radius: 8px; font-weight: 600; color: var(--sub); transition: background-color 160ms ease, color 160ms ease; }
    .lang-switch button.on { background: var(--brand); color: var(--brand-ink); }
    .full-head { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: clamp(1.25rem, 3vw, 2.5rem); align-items: center; margin-block: 0.75rem 2rem; }
    .full-head:has(.full-cover:empty) { grid-template-columns: 1fr; }
    .full-cover:empty { display: none; }
    .full-cover { order: 2; }
    .full-cover > img { display: block; width: 100%; height: auto; max-height: 520px; object-fit: contain; border-radius: var(--r); }
    .full-headline { font-weight: 800; font-size: clamp(1.8rem, 3.9vw, 3rem); line-height: 1.08; letter-spacing: -0.025em; text-wrap: balance; }
    .full-meta { margin-top: 1rem; }

    /* the story in brief */
    .brief { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.5rem clamp(1.5rem, 4vw, 3rem); background: var(--soft); border-radius: 20px; padding: clamp(1.15rem, 2.8vw, 2rem); margin-bottom: 2.5rem; }
    .brief h2, .think h2 { font-weight: 800; font-size: 1.25rem; line-height: 1.3; margin-bottom: 0.4rem; }
    .brief h2 span, .think h2 span { font: 700 0.9em var(--f-zh); margin-left: 0.25rem; }
    .brief p, .think p { font-family: var(--f-read); font-size: 1.1rem; line-height: 1.6; }
    .brief .zh, .think .zh { font-family: var(--f-zh); font-size: 1.02rem; line-height: 1.8; color: var(--sub); margin-top: 0.4rem; }
    .key { background: var(--hl); color: var(--hl-ink); font-weight: 700; padding: 0.05em 0.15em; border-radius: 3px; -webkit-box-decoration-break: clone; box-decoration-break: clone; }
    .brief-words { grid-column: 1 / -1; border-top: 1px solid var(--line); padding-top: 1.25rem; }
    .brief-words ul { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr)); gap: 0.15rem 2rem; }
    .brief-words li { padding-block: 0.3rem; line-height: 1.35; display: flex; align-items: center; justify-content: space-between; gap: 0.5rem; font-size: 1.1rem; font-weight: 600; }
    .brief-words li i { display: block; font: 400 1rem var(--f-zh); color: var(--sub); }
    .think { background: var(--brand); color: var(--brand-ink); border-radius: 20px; padding: clamp(1.25rem, 3vw, 2rem); margin-block: 2.5rem; }
    .think p { font-family: var(--f-ui); font-weight: 700; font-size: clamp(1.3rem, 2.4vw, 1.65rem); line-height: 1.3; max-width: 42ch; text-wrap: pretty; }
    .think .zh { color: inherit; font-weight: 400; font-size: 1.08rem; }

    /* article text (Atkinson Hyperlegible: dyslexia-friendly, no italics) */
    .bi-grid { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: clamp(1.75rem, 4vw, 3.5rem); }
    .bi-label { font-weight: 700; color: var(--muted); margin-bottom: 0.6rem; }
    .news-body, .trend-body { font-family: var(--f-read); font-size: 1.15rem; line-height: 1.75; letter-spacing: 0.005em; }
    .news-body p + p, .trend-body p + p, .bi-zh p + p { margin-top: 1.1em; }
    .bi-zh { font-family: var(--f-zh); font-size: 1.08rem; line-height: 2; color: var(--sub); }
    .lang-en .bi-grid, .lang-zh .bi-grid { grid-template-columns: minmax(0, 68ch); }
    .lang-en .bi-label, .lang-zh .bi-label { display: none; }
    .lang-en .bi-zh, .lang-zh .bi-en, .lang-en .brief .zh, .lang-en .think .zh, .lang-en .angle-zh { display: none; }
    .lang-zh .brief .en, .lang-zh .think .en, .lang-zh .angle-text { display: none; }
    .lang-zh .brief .zh, .lang-zh .think .zh { margin-top: 0; }
    .bw, .bwz { background: linear-gradient(transparent 56%, color-mix(in srgb, var(--hl) 80%, transparent) 56%); cursor: pointer; font-weight: 600; border-radius: 2px;
                -webkit-box-decoration-break: clone; box-decoration-break: clone; }
    .bw { padding-block: 0.15em; }
    .bw.pair-on, .bwz.pair-on { background: var(--hl); color: var(--hl-ink); }
    .tip { display: none; }
    .wordpop { position: fixed; z-index: 200; width: min(320px, calc(100vw - 24px)); background: #15172b; color: #fff; border-radius: 12px; padding: 0.85rem 1rem; box-shadow: 0 14px 34px -10px rgba(0, 0, 0, 0.5);
               font: 400 1.02rem/1.45 var(--f-read); visibility: hidden; opacity: 0; transform: scale(0.97); transition: opacity 125ms var(--out), transform 125ms var(--out), visibility 0s 125ms; pointer-events: none; }
    .wordpop.open { visibility: visible; opacity: 1; transform: none; transition: opacity 150ms var(--out), transform 150ms var(--out), visibility 0s; }
    .wordpop b { display: block; font: 400 1.08rem/1.5 var(--f-zh); color: #ffe45c; margin-top: 0.2rem; }

    /* study notes */
    .study-drawer { margin-top: 2.75rem; }
    .vocab-section-label, .causes-title { font-weight: 800; font-size: clamp(1.4rem, 2.4vw, 1.75rem); line-height: 1.2; letter-spacing: -0.02em; margin: 2.75rem 0 0.9rem; }
    .study-drawer > .vocab-section-label:first-child { margin-top: 0; }
    .vocab-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: clamp(1.5rem, 4vw, 3rem); }
    .vocab-item { border-top: 1px solid var(--line); padding-block: 1rem; }
    .vocab-phrase { display: flex; align-items: center; gap: 0.15rem; font-weight: 700; font-size: 1.22rem; line-height: 1.3; }
    .vocab-phrase > span:first-child { flex: 1; min-width: 0; }
    .vocab-zh { font: 500 1.08rem/1.6 var(--f-zh); color: var(--sub); }
    .vocab-sample { font-family: var(--f-read); font-size: 1.08rem; line-height: 1.6; margin-top: 0.35rem; }
    .phrase-table, .phrase-table tbody { display: block; width: 100%; }
    .phrase-table thead { display: none; }
    .phrase-table tr { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr); column-gap: clamp(1.5rem, 4vw, 3rem); border-top: 1px solid var(--line); padding-block: 1rem; }
    .phrase-table td { display: block; padding: 0; min-width: 0; }
    .phrase-table .en-col { display: flex; align-items: flex-start; justify-content: space-between; gap: 0.5rem; font-weight: 700; font-size: 1.15rem; line-height: 1.35; }
    .phrase-table .zh-col { grid-column: 1; font: 500 1.05rem/1.6 var(--f-zh); color: var(--sub); }
    .phrase-table .sample-col { grid-column: 2; grid-row: 1 / span 2; font-family: var(--f-read); font-size: 1.12rem; line-height: 1.65; }
    .en-col > span:first-child { padding-top: 0.35rem; min-width: 0; }
    .en-tools { display: flex; flex: none; }
    .causes-list, .writing-angles-list { display: grid; }
    .angle, .writing-angle-item { border-top: 1px solid var(--line); padding-block: 1.15rem; max-width: 80ch; }
    .angle-head, .writing-angle-header { display: flex; flex-wrap: wrap; align-items: center; gap: 0.1rem 0.5rem; font-size: 1.22rem; line-height: 1.3; }
    .writing-angle-label { font-weight: 700; }
    .angle-zh-label, .writing-angle-zh { font: 700 1.05rem var(--f-zh); color: var(--sub); }
    .angle-text, .writing-angle-text { font-family: var(--f-read); font-size: 1.12rem; line-height: 1.7; margin-top: 0.3rem; }
    .angle-zh { font: 400 1.05rem/1.85 var(--f-zh); color: var(--sub); margin-top: 0.4rem; }
    .article-note-section { background: var(--soft); border-radius: 20px; padding: clamp(1.15rem, 2.8vw, 1.75rem); margin-top: 2.75rem; }
    .note-label { font-weight: 800; font-size: 1.25rem; margin-bottom: 0.5rem; }
    .note-login-hint button { color: var(--brand); font-weight: 700; text-decoration: underline; text-underline-offset: 3px; min-height: 44px; }
    .note-textarea { display: none; width: 100%; min-height: 9rem; resize: vertical; font: 400 1.08rem/1.6 var(--f-read); color: var(--ink); background: var(--bg); border: 1px solid var(--muted); border-radius: 10px; padding: 0.8rem; caret-color: var(--brand); }
    .note-textarea::placeholder { color: var(--muted); }
    .note-save-row { display: none; align-items: center; gap: 0.8rem; margin-top: 0.7rem; }
    .article-actions { display: flex; flex-wrap: wrap; gap: 0.6rem; margin-top: 2rem; }

    /* ── my words: side drawer on wide screens, bottom sheet on phones ── */
    .saved-panel-overlay, .share-sheet { position: fixed; inset: 0; z-index: 150; background: rgba(12, 13, 26, 0.55); }
    .saved-panel-overlay { visibility: hidden; opacity: 0; transition: opacity 200ms var(--out), visibility 0s 200ms; }
    .saved-panel-overlay.open { visibility: visible; opacity: 1; transition: opacity 250ms var(--out), visibility 0s; }
    .saved-panel { position: absolute; inset: 0 0 0 auto; width: min(460px, 100%); background: var(--bg); display: flex; flex-direction: column; transform: translateX(100%); transition: transform 240ms var(--drawer); }
    .saved-panel-overlay.open .saved-panel { transform: none; transition-duration: 360ms; }
    .saved-panel-head { padding: 1.1rem 1.25rem; border-bottom: 1px solid var(--line); display: grid; gap: 0.8rem; }
    .saved-panel-top { display: flex; align-items: center; justify-content: space-between; }
    .saved-panel-title { font-weight: 800; font-size: 1.5rem; letter-spacing: -0.02em; }
    .saved-panel-actions { display: flex; flex-wrap: wrap; gap: 0.5rem; }
    .saved-panel-body { overflow-y: auto; overscroll-behavior: contain; padding: 0 1.25rem calc(2rem + env(safe-area-inset-bottom)); flex: 1; }
    .saved-empty { padding-top: 1.5rem; color: var(--sub); max-width: 34ch; }
    .saved-empty p + p { margin-top: 0.75rem; }
    .saved-vocab-item { position: relative; padding: 1rem 3rem 1rem 0; border-bottom: 1px solid var(--line); }
    .saved-vocab-remove { position: absolute; top: 0.75rem; right: -0.5rem; }
    .saved-vocab-phrase { font-weight: 700; font-size: 1.15rem; }
    .saved-vocab-zh { font-family: var(--f-zh); color: var(--sub); }
    .saved-vocab-sample { font-family: var(--f-read); margin-top: 0.25rem; }
    .share-sheet { display: grid; place-items: center; padding: 1rem; }
    .share-box { width: min(460px, 100%); max-height: 100%; overflow-y: auto; background: var(--bg); border-radius: 20px; padding: 1.4rem; }
    .share-label { font-weight: 800; font-size: 1.35rem; }
    .share-head { color: var(--sub); margin: 0.3rem 0 1rem; }
    .share-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); gap: 0.5rem; }
    .share-native { grid-column: 1 / -1; }
    .share-status { min-height: 1.5em; margin: 0.6rem 0; color: var(--brand); }
    .share-close { width: 100%; }

    /* ── phone tab bar ── */
    .tabbar { display: none; }

    /* ══ TABLET ═════════════════════════════════════════════════════════════ */
    @media (max-width: 1080px) {
      .today { grid-template-columns: minmax(0, 1fr); }
      .today-side { display: grid; grid-template-columns: minmax(0, 1fr); }
      .also { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1.25rem; }
      .also .story, .also .story:first-child { grid-template-columns: minmax(0, 1fr); align-content: start; border: 0; padding: 0; }
      .also .tile { aspect-ratio: 4 / 3; }
      .mag-grid, body.is-topic .mag { grid-template-columns: repeat(3, minmax(0, 1fr)); }
      body:not(.is-topic) .lib .mag-card:nth-child(4), body:not(.is-topic) .feat .mag-card:nth-child(n+7) { display: none; }
      .mag-split { grid-template-columns: minmax(0, 1fr); gap: 0; }
      .trending-box { position: static; }
      .trends-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .topbar-date { display: none; }
    }
    @media (max-width: 860px) {
      .bi-grid { grid-template-columns: minmax(0, 1fr); }
      .bi-grid .bi-zh { border-top: 1px solid var(--line); padding-top: 1.75rem; }
      .lang-zh .bi-grid .bi-zh { border: 0; padding: 0; }
    }

    /* ══ PHONE ══════════════════════════════════════════════════════════════ */
    @media (max-width: 640px) {
      :root { --head: 56px; }
      .topbar-right .btn, .topbar-right .auth-user-pill { display: none !important; }
      .lead { grid-template-columns: minmax(0, 1fr); border-radius: 18px; }
      .lead .tile { aspect-ratio: 4 / 2.9; min-height: 0; height: auto; }
      .lead-text { padding: 0.25rem 1.15rem 1.35rem; gap: 0.8rem; }
      .lead .story-t { font-size: clamp(1.55rem, 7.4vw, 2rem); }
      .lead .excerpt { display: none; }
      .also { grid-template-columns: minmax(0, 1fr); gap: 0; }
      .also .story, .also .story:first-child { grid-template-columns: 104px minmax(0, 1fr); align-items: center; padding-block: 0.85rem; border-top: 1px solid var(--line); }
      .also .story:first-child { border-top: 0; padding-top: 0; }
      .also .tile { aspect-ratio: 1; }
      .mag-grid, body.is-topic .mag { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.6rem 0.9rem; }
      body:not(.is-topic) .lib .mag-card:nth-child(4) { display: flex; }
      .mag-card .story-t { font-size: 1.08rem; }
      .mag-card .meta .src, body.is-topic .story .src { display: none; }
      .mag-list-item { grid-template-columns: 112px minmax(0, 1fr); gap: 0.9rem; padding-block: 0.95rem; }
      .mag-list-item .tile { aspect-ratio: 1; border-radius: 10px; }
      .mag-list-item .story-t { font-size: 1.12rem; }
      .mag-list-item .excerpt { display: none; }
      .trends-grid { grid-template-columns: minmax(0, 1fr); }
      .topic-inner { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.25rem; }
      .topic-nav { max-height: calc(100dvh - var(--head) - 64px - env(safe-area-inset-bottom)); }
      .line-stop { font-size: 1rem; padding-inline: 0.5rem; }
      .full-overlay-inner { padding-bottom: calc(6.5rem + env(safe-area-inset-bottom)); }
      .full-head { grid-template-columns: minmax(0, 1fr); gap: 1.1rem; margin-block: 0.25rem 1.5rem; }
      .full-cover { order: 0; }
      .full-close-btn { padding-inline: 0.8rem; }
      .lang-switch button { padding-inline: 0.75rem; }
      .brief { grid-template-columns: minmax(0, 1fr); margin-inline: calc(var(--gut) * -1); border-radius: 0; padding-inline: var(--gut); }
      .vocab-grid { grid-template-columns: minmax(0, 1fr); }
      .phrase-table tr { grid-template-columns: minmax(0, 1fr); }
      .phrase-table .sample-col { grid-column: 1; grid-row: auto; margin-top: 0.4rem; }
      .mini { width: 44px; height: 44px; }
      .article-actions { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); }
      .act-btn { padding-inline: 0.4rem; }
      .mag-footer { padding-bottom: calc(6.5rem + env(safe-area-inset-bottom)); }
      .mag-footer-inner { grid-template-columns: minmax(0, 1fr); }
      .saved-panel { inset: auto 0 0; width: 100%; height: 88dvh; border-radius: 20px 20px 0 0; transform: translateY(100%); }
      .share-sheet { place-items: end center; }
      .tabbar { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); position: fixed; inset: auto 0 0; z-index: 120; background: var(--bg); border-top: 1px solid var(--line); padding: 0.3rem 0.4rem calc(0.3rem + env(safe-area-inset-bottom)); }
      .tab { display: grid; justify-items: center; gap: 0.15rem; min-height: 52px; align-content: center; border-radius: 10px; font-weight: 600; font-size: 0.85rem; color: var(--muted); transition: transform 160ms var(--out); }
      .tab .ico { width: 24px; height: 24px; }
      .tab.on { color: var(--brand); }
    }
    @media (max-width: 340px) { .logo-zh { display: none; } .also .story, .mag-list-item { grid-template-columns: 84px minmax(0, 1fr); } }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { animation: none !important; transform: none !important; transition-property: opacity, color, background-color, visibility !important; }
      .saved-panel-overlay:not(.open) .saved-panel { visibility: hidden; }
    }
    @media print { .site-header, .tabbar, .mag-footer { display: none; } }
"""

# ── JS ────────────────────────────────────────────────────────────────────────

JS = """
  // Header date
  (function() {
    var el = document.getElementById('today-date');
    if (el) el.textContent = new Date().toLocaleDateString('en-HK', {
      weekday:'long', year:'numeric', month:'long', day:'numeric',
      timeZone:'Asia/Hong_Kong'
    });
  })();

  // Topics: the panel in the header, and showing one topic at a time
  function toggleTopics(open) {
    var nav = document.getElementById('topic-nav');
    var on = nav.classList.toggle('open', open);
    document.getElementById('btn-topics').setAttribute('aria-expanded', on);
    document.getElementById('btn-more').setAttribute('aria-expanded', on);
    _syncTabs();
  }
  document.addEventListener('click', function(e) {
    if (document.querySelector('.topic-nav.open') && !e.target.closest('.site-header, .tabbar')) toggleTopics(false);
  });

  // Theme row: anything that wraps past the first line is hidden (it stays under "More topics")
  function fitThemes() {
    var list = document.querySelectorAll('.theme-list .theme');
    list.forEach(function(b) { b.style.visibility = b.offsetTop > list[0].offsetTop + 8 ? 'hidden' : ''; });
    var cur = document.querySelector('.theme-list .theme.active');
    document.getElementById('btn-more').classList.toggle('active', !!cur && cur.style.visibility === 'hidden');
  }
  window.addEventListener('resize', fitThemes);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitThemes);
  fitThemes();

  function filterCards(cat) {
    closeFull();
    toggleTopics(false);
    var home = cat === 'all';
    document.body.classList.toggle('is-topic', !home);
    document.querySelectorAll('.line-stop, .theme[data-cat]').forEach(function(b) {
      b.classList.toggle('active', b.dataset.cat === cat);
      if (b.dataset.cat === cat && !home) document.getElementById('topic-title').textContent = b.firstChild.textContent;
    });
    document.querySelectorAll('.mag [data-cat]').forEach(function(c) {
      c.hidden = !(home || c.dataset.cat.split(' ').indexOf(cat) !== -1);
    });
    document.querySelectorAll('.today, .mag-section').forEach(function(sec) {
      sec.hidden = !home && !sec.querySelector('[data-cat]:not([hidden])');
      // one topic = one continuous list, so the per-section headings step aside
      var h = sec.classList.contains('mag-section') && sec.querySelector('.mag-head:not(.home-only)');
      if (h) h.hidden = !home;
    });
    fitThemes();
    _syncTabs();
    window.scrollTo(0, 0);
  }

  var _lang = 'both';
  try { _lang = localStorage.getItem('hkdse_lang') || (window.innerWidth < 640 ? 'en' : 'both'); } catch (e) {}
  function setLang(lang, btn) {
    _lang = lang;
    try { localStorage.setItem('hkdse_lang', lang); } catch (e) {}
    var body = document.getElementById('full-body');
    if (body) { body.classList.remove('lang-both', 'lang-en', 'lang-zh'); body.classList.add('lang-' + lang); }
    document.querySelectorAll('.lang-switch button').forEach(function(b) { b.classList.toggle('on', b.dataset.lang === lang); });
  }

  function _syncTabs() {
    var t = document.querySelector('.topic-nav.open') || document.body.classList.contains('is-topic');
    document.getElementById('tab-home').classList.toggle('on', !t);
    document.getElementById('tab-topics').classList.toggle('on', !!t);
  }
  function tabTo(where) {
    if (where === 'home') filterCards('all');
    else if (where === 'topics') toggleTopics();
    else if (where === 'vocab') toggleSavedPanel();
    else if (window._fb && window._fb.auth.currentUser) signOutGoogle();
    else signInWithGoogle();
  }

  // Phones keep an old copy of the page for a while; reload when a newer version is published
  (function() {
    var mine = document.querySelector('meta[name="build"]');
    if (!mine || !window.fetch) return;
    fetch(location.pathname + '?b=' + Date.now(), { cache: 'no-store' }).then(function(r) { return r.text(); }).then(function(t) {
      var m = t.match(/<meta name="build" content="([0-9]+)"/);
      if (m && m[1] !== mine.content && !sessionStorage.getItem('reloaded-' + m[1])) {
        sessionStorage.setItem('reloaded-' + m[1], '1');
        location.reload();
      }
    }).catch(function() {});
  })();

  // Text-to-speech
  function speak(text) {
    if (!window.speechSynthesis) { alert('Your browser does not support text-to-speech.'); return; }
    window.speechSynthesis.cancel();
    var u = new SpeechSynthesisUtterance(text);
    u.lang = 'en-GB'; u.rate = 0.82; u.pitch = 1.0;
    window.speechSynthesis.speak(u);
  }

  // ── SAVED VOCAB (localStorage, no account needed) ─────────────────────────
  var ICO = function(n) { return '<svg class="ico" aria-hidden="true"><use href="#i-' + n + '"/></svg>'; };
  var SAVED_EMPTY = '<div class="saved-empty"><p>No words yet. Tap the bookmark ' + ICO('save') + ' beside any word or phrase to keep it here.</p><p>Your list is stored in this browser. Sign in to see it on your other devices.</p></div>';
  var STORAGE_KEY = 'hkdse_saved_vocab';

  function _loadSaved() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]'); }
    catch(e) { return []; }
  }
  function _saveSaved(list) {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(list)); } catch(e) {}
  }
  function _updateBadge() {
    var list = _loadSaved();
    var badge = document.getElementById('saved-count-badge');
    if (badge) badge.textContent = list.length > 0 ? list.length : '';
  }

  function saveVocab(phrase, zh, sample, btn) {
    var list = _loadSaved();
    var already = list.some(function(x){ return x.phrase === phrase; });
    if (already) {
      // Toggle off — remove it
      list = list.filter(function(x){ return x.phrase !== phrase; });
      _saveSaved(list);
      _updateBadge();
      if (btn) { btn.classList.remove('saved'); btn.title = 'Save to My List'; }
      renderSavedPanel();
      return;
    }
    list.push({ phrase: phrase, zh: zh, sample: sample, saved: Date.now() });
    _saveSaved(list);
    _updateBadge();
    if (btn) { btn.classList.add('saved'); btn.title = 'Saved! Click to remove'; }
    renderSavedPanel();
  }

  function removeSaved(phrase) {
    var list = _loadSaved().filter(function(x){ return x.phrase !== phrase; });
    _saveSaved(list);
    _updateBadge();
    renderSavedPanel();
    // un-highlight any matching save buttons on page
    document.querySelectorAll('.save-vocab-btn, .save-vocab-btn-sm').forEach(function(b) {
      var onclick = b.getAttribute('onclick') || '';
      if (onclick.indexOf(phrase.replace(/'/g,"\\'")) !== -1) {
        b.classList.remove('saved'); b.title = 'Save to My List';
      }
    });
  }

  function clearSaved() {
    if (!confirm('Clear your entire saved vocab list?')) return;
    _saveSaved([]);
    _updateBadge();
    renderSavedPanel();
    document.querySelectorAll('.save-vocab-btn, .save-vocab-btn-sm').forEach(function(b){
      b.classList.remove('saved'); b.title = 'Save to My List';
    });
  }

  function renderSavedPanel() {
    var list = _loadSaved();
    var body = document.getElementById('saved-panel-body');
    if (!body) return;
    if (list.length === 0) {
      body.innerHTML = SAVED_EMPTY;
      return;
    }
    body.innerHTML = list.map(function(item) {
      var ph = item.phrase.replace(/</g,'&lt;').replace(/>/g,'&gt;');
      var zh = item.zh.replace(/</g,'&lt;').replace(/>/g,'&gt;');
      var sm = item.sample.replace(/</g,'&lt;').replace(/>/g,'&gt;');
      var phEsc = item.phrase.replace(/'/g,"\\'").replace(/"/g,'&quot;');
      return '<div class="saved-vocab-item">' +
        '<button class="mini saved-vocab-remove" onclick="removeSaved(\\'' + phEsc + '\\')" title="Remove" aria-label="Remove">' + ICO('close') + '</button>' +
        '<div class="saved-vocab-phrase">' + ph +
          ' <button class="mini speak-btn" onclick="speak(\\'' + phEsc + '\\')" aria-label="Listen">' + ICO('sound') + '</button></div>' +
        '<div class="saved-vocab-zh">' + zh + '</div>' +
        (sm ? '<div class="saved-vocab-sample">\\"' + sm + '\\"</div>' : '') +
        '</div>';
    }).join('');
  }

  function toggleSavedPanel() {
    var overlay = document.getElementById('saved-panel-overlay');
    if (!overlay) return;
    overlay.classList.toggle('open');
    if (overlay.classList.contains('open')) renderSavedPanel();
  }

  // ── PRINT / SAVE AS PDF ───────────────────────────────────────────────────
  // Builds a clean, separate print page (works in Chrome, Safari, Edge, phones),
  // instead of printing the whole website.
  var PRINT_CSS = [
    '@page { size: A4; margin: 16mm 14mm; }',
    'body { font-family: "Atkinson Hyperlegible Next", Arial, "Noto Sans HK", sans-serif; color: #111; margin: 0; font-size: 11.5pt; line-height: 1.6; }',
    'h1 { font-family: Archivo, Arial, sans-serif; font-size: 20pt; line-height: 1.15; margin: 0 0 4pt; }',
    '.brand { font-family: Archivo, Arial, sans-serif; font-size: 9pt; color: #555; border-bottom: 2px solid #111; padding-bottom: 4pt; margin-bottom: 10pt; display: flex; justify-content: space-between; }',
    '.meta { font-family: Archivo, Arial, sans-serif; font-size: 9.5pt; color: #555; margin: 0 0 12pt; }',
    'table.bi { width: 100%; border-collapse: collapse; table-layout: fixed; }',
    'table.bi td { vertical-align: top; padding: 0 8pt; }',
    'table.bi td.en { border-right: 1px solid #bbb; padding-left: 0; }',
    'table.bi td.zh { font-family: "Noto Sans HK", sans-serif; font-size: 11pt; line-height: 1.85; padding-right: 0; }',
    '.colhead { font-family: Archivo, Arial, sans-serif; font-size: 8.5pt; color: #666; margin-bottom: 4pt; }',
    'p { margin: 0 0 8pt; orphans: 3; widows: 3; }',
    '.bw, .bwz { font-weight: 700; background: #fff3a8; -webkit-print-color-adjust: exact; print-color-adjust: exact; }',
    '.tip { display: none; }',
    'h2 { font-family: Archivo, Arial, sans-serif; font-size: 13pt; margin: 16pt 0 6pt; border-top: 1px solid #999; padding-top: 8pt; }',
    '.vocab-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6pt 14pt; }',
    '.vocab-item { break-inside: avoid; border: 1px solid #ccc; padding: 5pt 7pt; }',
    '.vocab-phrase { font-weight: 700; }',
    '.vocab-num { display: none; }',
    '.vocab-zh { font-family: "Noto Sans HK", sans-serif; color: #333; }',
    '.vocab-sample { color: #333; font-size: 11pt; }',
    'table.phrase-table, table.vlist { width: 100%; border-collapse: collapse; font-size: 10pt; }',
    'table.phrase-table th, table.phrase-table td, table.vlist th, table.vlist td { border: 1px solid #bbb; padding: 4pt 6pt; text-align: left; vertical-align: top; }',
    'table.phrase-table tr, table.vlist tr { break-inside: avoid; }',
    '.vocab-section-label, .causes-title, h2 { font-family: Archivo, Arial, sans-serif; font-weight: 700; margin: 10pt 0 4pt; break-after: avoid; page-break-after: avoid; }',
    '.angle-zh, .angle-zh-label { font-family: "Noto Sans HK", sans-serif; color: #333; }',
    '.angle { margin-bottom: 6pt; break-inside: avoid; }',
    '.causes-list li { margin-bottom: 5pt; }',
    '.footer { margin-top: 18pt; font-family: Archivo, Arial, sans-serif; font-size: 8.5pt; color: #777; border-top: 1px solid #ccc; padding-top: 4pt; }',
    '.hint { font-family: Arial, sans-serif; background: #fffbe6; border: 1px solid #e5d27a; padding: 8pt 10pt; margin-bottom: 12pt; font-size: 10pt; }',
    '@media print { .hint { display: none; } }'
  ].join(' ');
  var PRINT_FONTS = 'https://fonts.googleapis.com/css2?family=Archivo:wght@600;800&family=Atkinson+Hyperlegible+Next:wght@400;700&family=Noto+Sans+HK:wght@400;700&display=swap';

  function _esc(t) {
    return String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  // Open the print tab straight away (inside the click) so pop-up blockers allow it
  function _openPrintWindow() {
    var w = window.open('', '_blank');
    if (!w) {
      alert('Your browser blocked the print page. Allow pop-ups for this site, then press Print again.');
      return null;
    }
    w.document.write('<p style="font-family:Arial,sans-serif;padding:2rem">Preparing your printout…</p>');
    return w;
  }

  function _fillPrintWindow(w, title, inner) {
    var today = new Date().toLocaleDateString('en-HK', { year: 'numeric', month: 'long', day: 'numeric' });
    w.document.open();
    w.document.write('<!doctype html><html lang="en"><head><meta charset="utf-8">' +
      '<meta name="viewport" content="width=device-width, initial-scale=1">' +
      '<title>' + _esc(title) + '</title><link rel="stylesheet" href="' + PRINT_FONTS + '">' +
      '<style>' + PRINT_CSS + '</style></head><body>' +
      '<div class="hint">To save a PDF, choose <b>Save as PDF</b> (or Microsoft Print to PDF) as the printer.</div>' +
      '<div class="brand"><span>HKDSE Daily 每日英語</span><span>' + _esc(today) + '</span></div>' +
      inner +
      '<div class="footer">buddygogo.github.io/hkdse-daily · For educational use</div>' +
      '</body></html>');
    w.document.close();
    var go = function() { try { w.focus(); w.print(); } catch (e) {} };
    if (w.document.fonts && w.document.fonts.ready) {
      w.document.fonts.ready.then(function() { setTimeout(go, 250); });
    } else {
      setTimeout(go, 900);
    }
  }

  // Library articles keep their full text in a/<id>.html until needed
  function _ensureLoaded(uid) {
    var src = document.getElementById('body-' + uid);
    if (!src) return Promise.reject(new Error('missing'));
    if (!src.dataset.src || src.dataset.loaded) return Promise.resolve(src);
    return fetch(src.dataset.src).then(function(r) {
      if (!r.ok) throw new Error(r.status);
      return r.text();
    }).then(function(html) {
      src.innerHTML = html;
      src.dataset.loaded = '1';
      if (window._applyUserState) window._applyUserState(src);
      return src;
    });
  }

  function printArticle(uid, mode) {
    var w = _openPrintWindow();
    if (!w) return;
    _ensureLoaded(uid).then(function(src) {
      var head = (document.getElementById('hl-' + uid) || {}).textContent || 'HKDSE Daily';
      var metaEl = document.getElementById('meta-' + uid);
      var meta = metaEl ? metaEl.innerText.trim() : '';

      var enEl = src.querySelector('.bi-en') || src.querySelector('.news-body, .trend-body, .card-summary');
      var zhEl = src.querySelector('.bi-zh');
      var en = enEl ? enEl.cloneNode(true) : document.createElement('div');
      en.querySelectorAll('.bi-label, .tip').forEach(function(x) { x.remove(); });
      var zh = zhEl ? zhEl.cloneNode(true) : null;
      if (zh) zh.querySelectorAll('.bi-label').forEach(function(x) { x.remove(); });

      var body;
      if (mode === 'both' && zh) {
        body = '<table class="bi"><tr><td class="en"><div class="colhead">English</div>' + en.innerHTML +
               '</td><td class="zh"><div class="colhead">中文翻譯</div>' + zh.innerHTML + '</td></tr></table>';
      } else {
        body = '<div class="en">' + en.innerHTML + '</div>';
      }

      // study notes: vocabulary, phrases, writing angles (no buttons or personal notes)
      var notes = '';
      var dr = src.querySelector('.study-drawer');
      if (dr) {
        var c = dr.cloneNode(true);
        c.querySelectorAll('.bi-grid, .article-note-section, .article-actions, .causes-block, button, .tip').forEach(function(x) { x.remove(); });
        if (c.textContent.trim()) notes += c.innerHTML;
      }
      var cb = src.querySelector('.causes-block');
      if (cb) notes += cb.outerHTML;
      if (notes) notes = '<h2>Study notes</h2>' + notes;

      _fillPrintWindow(w, head, '<h1>' + _esc(head) + '</h1><p class="meta">' + _esc(meta) + '</p>' + body + notes);
    }).catch(function() {
      w.close();
      alert('Could not load this article. Check your connection and try again.');
    });
  }

  function printSavedVocab() {
    var list = _loadSaved();
    if (!list.length) { alert('Your saved list is empty. Tap the bookmark next to any word or phrase to save it.'); return; }
    var w = _openPrintWindow();
    if (!w) return;
    var rows = list.map(function(it, i) {
      return '<tr><td>' + (i + 1) + '</td><td><b>' + _esc(it.phrase) + '</b></td><td class="zh">' + _esc(it.zh) +
             '</td><td><i>' + _esc(it.sample) + '</i></td></tr>';
    }).join('');
    _fillPrintWindow(w, 'My saved vocabulary',
      '<h1>My saved vocabulary</h1><p class="meta">' + list.length + ' words and phrases</p>' +
      '<table class="vlist"><tr><th>#</th><th>Word / phrase</th><th>中文</th><th>Example sentence</th></tr>' + rows + '</table>');
  }

  // ── LISTEN (read the English article aloud) ─────────────────────────────
  var _listenBtn = null;
  function listenArticle(uid, btn) {
    if (!window.speechSynthesis) { alert('Your browser does not support reading aloud.'); return; }
    if (_listenBtn) {  // second tap stops
      var was = _listenBtn;
      window.speechSynthesis.cancel();
      _listenBtn.lastElementChild.textContent = 'Listen';
      _listenBtn = null;
      if (was === btn) return;
    }
    _ensureLoaded(uid).then(function(src) {
      var en = src.querySelector('.bi-en') || src.querySelector('.news-body, .trend-body, .card-summary');
      if (!en) return;
      var c = en.cloneNode(true);
      c.querySelectorAll('.tip, .bi-label').forEach(function(x) { x.remove(); });
      var u = new SpeechSynthesisUtterance(c.innerText);
      u.lang = 'en-GB'; u.rate = 0.9;
      u.onend = function() { if (_listenBtn) { _listenBtn.lastElementChild.textContent = 'Listen'; _listenBtn = null; } };
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(u);
      _listenBtn = btn;
      btn.lastElementChild.textContent = 'Stop';
    });
  }

  // ── SHARE ─────────────────────────────────────────────────────────────────
  function _articleUrl(uid) {
    return location.origin + location.pathname + '#' + encodeURIComponent(uid);
  }

  function shareArticle(uid) {
    var head = ((document.getElementById('hl-' + uid) || {}).textContent || 'HKDSE Daily').trim();
    var url = _articleUrl(uid);
    var text = head + ' | HKDSE Daily 每日英語';
    var u = encodeURIComponent(url), t = encodeURIComponent(text);
    var links = [
      ['WhatsApp', 'https://wa.me/?text=' + t + '%20' + u],
      ['Facebook', 'https://www.facebook.com/sharer/sharer.php?u=' + u],
      ['Threads', 'https://www.threads.net/intent/post?text=' + t + '%20' + u],
      ['X', 'https://twitter.com/intent/tweet?text=' + t + '&url=' + u],
      ['Telegram', 'https://t.me/share/url?url=' + u + '&text=' + t],
      ['LINE', 'https://social-plugins.line.me/lineit/share?url=' + u],
      ['Email', 'mailto:?subject=' + t + '&body=' + t + '%0A%0A' + u]
    ];
    var grid = document.getElementById('share-grid');
    var sheet = document.getElementById('share-sheet');
    var status = document.getElementById('share-status');
    if (!grid || !sheet) return;
    grid.innerHTML = '';
    if (navigator.share) {
      var more = document.createElement('button');
      more.className = 'share-opt share-native';
      more.textContent = 'Share via phone…';
      more.onclick = function() { navigator.share({ title: head, text: text, url: url }).catch(function(){}); };
      grid.appendChild(more);
    }
    links.forEach(function(l) {
      var a = document.createElement('a');
      a.className = 'share-opt';
      a.href = l[1];
      a.target = '_blank';
      a.rel = 'noopener';
      a.textContent = l[0];
      grid.appendChild(a);
    });
    var copy = document.createElement('button');
    copy.className = 'share-opt';
    copy.textContent = 'Copy link';
    copy.onclick = function() {
      var done = function() { status.textContent = 'Link copied. Paste it into Instagram, WeChat or any chat.'; };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function() { window.prompt('Copy this link:', url); });
      else window.prompt('Copy this link:', url);
    };
    grid.appendChild(copy);
    status.textContent = '';
    document.getElementById('share-head').textContent = head;
    sheet.hidden = false;
  }

  function closeShare() {
    var sheet = document.getElementById('share-sheet');
    if (sheet) sheet.hidden = true;
  }

  // Shared links (…/#<article id>) open that article directly
  window.addEventListener('load', function() {
    var id = decodeURIComponent(location.hash.replace(/^#/, ''));
    if (id && document.getElementById('body-' + id)) openFull(id);
  });

  // On load: mark already-saved buttons and sync badge
  (function() {
    var list = _loadSaved();
    _updateBadge();
    if (list.length === 0) return;
    var phrases = list.map(function(x){ return x.phrase; });
    document.querySelectorAll('.save-vocab-btn, .save-vocab-btn-sm').forEach(function(b) {
      var onclick = b.getAttribute('onclick') || '';
      phrases.forEach(function(ph) {
        if (onclick.indexOf(ph.replace(/'/g,"\\'")) !== -1) {
          b.classList.add('saved'); b.title = 'Saved! Click to remove';
        }
      });
    });
  })();

  // ── FULL-SCREEN ARTICLE / TREND VIEWER ──────────────────────────────────────
  // Library articles load their full text on demand from a/<id>.html
  function openFull(uid) {
    var srcBody = document.getElementById('body-' + uid);
    if (srcBody && srcBody.dataset.src && !srcBody.dataset.loaded) {
      srcBody.classList.add('loading');
      fetch(srcBody.dataset.src).then(function(r) {
        if (!r.ok) throw new Error(r.status);
        return r.text();
      }).then(function(html) {
        srcBody.innerHTML = html;
        srcBody.dataset.loaded = '1';
        srcBody.classList.remove('loading');
        _openFullNow(uid);
      }).catch(function() {
        srcBody.classList.remove('loading');
        alert('Could not load this article. Check your connection and try again.');
      });
      return;
    }
    _openFullNow(uid);
  }

  var _scrollBeforeFull = 0;
  function openLink(e, uid) {
    if (e.metaKey || e.ctrlKey || e.shiftKey) return true;   // let "open in new tab" work
    openFull(uid);
    return false;
  }

  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  var _lastFocus = null;
  function _openFullNow(uid) {
    var overlay = document.getElementById('full-overlay');
    var srcHead = document.getElementById('hl-'   + uid);
    var srcMeta = document.getElementById('meta-' + uid);
    var srcBody = document.getElementById('body-' + uid);
    if (!overlay || !srcBody) return;
    if (!overlay.classList.contains('open')) {
      _scrollBeforeFull = window.scrollY;
      _lastFocus = document.activeElement;
      // the phone's own Back button closes the article instead of leaving the site
      history.pushState({ full: uid }, '', '#' + uid);
    }
    toggleTopics(false);
    document.getElementById('full-headline').textContent = srcHead ? srcHead.textContent : '';
    document.getElementById('full-meta').innerHTML = srcMeta ? srcMeta.innerHTML : '';

    var cover = document.getElementById('full-cover');
    cover.innerHTML = '';
    if (srcBody.dataset.photo) {
      var im = document.createElement('img'); im.src = srcBody.dataset.photo; im.alt = '';
      cover.appendChild(im);
    } else {
      var holder = srcBody.closest('.story'), tile = holder && holder.querySelector('.tile');
      if (tile) cover.appendChild(tile.cloneNode(true));
    }

    var bodyEl = document.getElementById('full-body');
    var clone = srcBody.cloneNode(true);
    clone.hidden = false;
    clone.removeAttribute('id');
    clone.querySelectorAll('[id]').forEach(function(el) { el.id = 'full-' + el.id; });
    clone.querySelectorAll('.bw').forEach(function(el) { el.tabIndex = 0; el.setAttribute('role', 'button'); });
    bodyEl.innerHTML = '';
    bodyEl.appendChild(clone);
    setLang(_lang);
    if (window._applyUserState) window._applyUserState(clone);

    overlay.scrollTop = 0;
    overlay.classList.add('open');
    document.documentElement.style.overflow = 'hidden';
    overlay.focus({ preventScroll: true });
  }

  function closeFull(fromBack) {
    var overlay = document.getElementById('full-overlay');
    if (!overlay || !overlay.classList.contains('open')) return;
    overlay.classList.remove('open');
    _wpHide();
    document.documentElement.style.overflow = '';
    window.scrollTo(0, _scrollBeforeFull);
    if (_lastFocus && _lastFocus.focus) _lastFocus.focus({ preventScroll: true });
    if (fromBack !== true && history.state && history.state.full) history.back();
    if (window.speechSynthesis && _listenBtn) { window.speechSynthesis.cancel(); _listenBtn.lastElementChild.textContent = 'Listen'; _listenBtn = null; }
  }
  window.addEventListener('popstate', function() { closeFull(true); });

  // Paired highlights: English phrase N <-> Chinese phrase N within the same article
  function _pairToggle(el, on) {
    var grid = el.closest('.bi-grid');
    if (!grid) return;
    grid.querySelectorAll('[data-k="' + el.dataset.k + '"]').forEach(function(x) {
      if (x.classList.contains('bw') || x.classList.contains('bwz')) x.classList.toggle('pair-on', on);
    });
  }
  document.addEventListener('mouseover', function(e) {
    var el = e.target.closest && e.target.closest('.bw[data-k], .bwz[data-k]');
    if (el) _pairToggle(el, true);
  });
  document.addEventListener('mouseout', function(e) {
    var el = e.target.closest && e.target.closest('.bw[data-k], .bwz[data-k]');
    if (el) _pairToggle(el, false);
  });
  document.addEventListener('click', function(e) {
    var el = e.target.closest && e.target.closest('.bw[data-k], .bwz[data-k]');
    if (!el) return;
    var grid = el.closest('.bi-grid');
    if (!grid) return;
    var wasOn = el.classList.contains('pair-on') && el.dataset.tapped === '1';
    grid.querySelectorAll('.pair-on').forEach(function(x){ x.classList.remove('pair-on'); x.dataset.tapped = ''; });
    if (!wasOn) { _pairToggle(el, true); el.dataset.tapped = '1'; }
  });

  // Word meanings: one pop-up, always kept inside the screen
  var _wp = document.getElementById('wordpop'), _wpFor = null;
  function _wpShow(el) {
    var en = el.querySelector('.tip-en'), zh = el.querySelector('.tip-zh');
    if (!en) return;
    _wpFor = el;
    _wp.innerHTML = '<span></span><b lang="zh-Hant"></b>';
    _wp.firstChild.textContent = en.textContent;
    _wp.lastChild.textContent = zh ? zh.textContent : '';
    var r = el.getClientRects()[0], w = _wp.offsetWidth, h = _wp.offsetHeight, vw = document.documentElement.clientWidth;
    var x = Math.max(12, Math.min(vw - w - 12, r.left + r.width / 2 - w / 2));
    var head = document.querySelector('.site-header').offsetHeight, below = el.getBoundingClientRect().bottom + 10;
    var above = r.top - h - 10 > head;
    var y = above ? r.top - h - 10 : Math.max(8, Math.min(below, window.innerHeight - h - 8));
    _wp.style.left = x + 'px';
    _wp.style.top = y + 'px';
    _wp.style.transformOrigin = (r.left + r.width / 2 - x) + 'px ' + (above ? '100%' : '0');
    _wp.classList.add('open');
  }
  function _wpHide() { _wp.classList.remove('open'); _wpFor = null; }
  if (window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    document.addEventListener('mouseover', function(e) { var b = e.target.closest('.bw'); if (b) { if (b !== _wpFor) _wpShow(b); } else if (_wpFor) _wpHide(); });
  }
  document.addEventListener('click', function(e) {
    var b = e.target.closest('.bw');
    if (b && (b !== _wpFor || e.detail === 0)) _wpShow(b); else if (!b && _wpFor) _wpHide();
  });
  document.addEventListener('keydown', function(e) {
    if ((e.key === 'Enter' || e.key === ' ') && e.target.classList && e.target.classList.contains('bw')) { e.preventDefault(); e.target.click(); }
  });
  document.getElementById('full-overlay').addEventListener('scroll', function() { if (_wpFor) _wpHide(); }, { passive: true });

  // Close on Escape key
  document.addEventListener('keydown', function(e) {
    if (e.key !== 'Escape') return;
    if (_wp.classList.contains('open')) { _wpHide(); return; }
    if (!document.getElementById('share-sheet').hidden) { closeShare(); return; }
    if (document.getElementById('saved-panel-overlay').classList.contains('open')) { toggleSavedPanel(); return; }
    if (document.querySelector('.topic-nav.open')) { toggleTopics(false); return; }
    closeFull();
  });

  // ── FIREBASE: GOOGLE AUTH + FIRESTORE SYNC ───────────────────────────────
  (function() {
    var FB_CONFIG = {
      apiKey: "AIzaSyDJCiCOCJUOMHRzvInUBCeJU6NUewbPKGM",
      authDomain: "hkdse-daily.firebaseapp.com",
      projectId: "hkdse-daily",
      storageBucket: "hkdse-daily.firebasestorage.app",
      messagingSenderId: "993113747556",
      appId: "1:993113747556:web:65e4738a200f0ec154af71"
    };

    function initFirebase() {
      if (typeof firebase === 'undefined') { setTimeout(initFirebase, 200); return; }
      try { firebase.app(); } catch(e) { firebase.initializeApp(FB_CONFIG); }
      var auth = firebase.auth();
      var db   = firebase.firestore();
      window._fb = { auth: auth, db: db };

      auth.onAuthStateChanged(function(user) {
        var loginBtn  = document.getElementById('auth-login-btn');
        var userPill  = document.getElementById('auth-user-pill');
        if (user) {
          if (loginBtn) loginBtn.style.display = 'none';
          if (userPill) {
            userPill.style.display = 'flex';
            var av = userPill.querySelector('.auth-avatar');
            var nm = userPill.querySelector('.auth-user-name');
            if (av) av.textContent = (user.displayName || user.email || '?').trim().charAt(0).toUpperCase();
            if (nm) nm.textContent = user.displayName || user.email;
          }
          var tm = document.getElementById('tab-me');
          if (tm) tm.lastElementChild.textContent = 'Sign out';
          _loadCloudVocab(user.uid);
          _loadCloudNotes(user.uid);
        } else {
          if (loginBtn) loginBtn.style.display = 'flex';
          if (userPill) userPill.style.display = 'none';
          _notesCache = {};
        }
        _applyUserState(document);
      });
    }
    initFirebase();

    var _notesCache = {};

    // Sync note boxes and saved-vocab highlights inside `root`
    // (the page, a lazily loaded article, or the full-screen copy)
    function _applyUserState(root) {
      var signedIn = !!(window._fb && window._fb.auth.currentUser);
      root.querySelectorAll('.article-note-section').forEach(function(sec) {
        var hint = sec.querySelector('.note-login-hint');
        var area = sec.querySelector('.note-textarea');
        var row  = sec.querySelector('.note-save-row');
        if (hint) hint.style.display = signedIn ? 'none' : '';
        if (area) {
          area.style.display = signedIn ? 'block' : 'none';
          var key = sec.dataset.note;
          if (signedIn && key && _notesCache[key] !== undefined && !area.value) area.value = _notesCache[key];
        }
        if (row) row.style.display = signedIn ? 'flex' : 'none';
      });
      var saved = _loadSaved().map(function(x){ return x.phrase.replace(/'/g,"\'"); });
      root.querySelectorAll('.save-vocab-btn, .save-vocab-btn-sm').forEach(function(b) {
        var oc = b.getAttribute('onclick') || '';
        if (saved.some(function(p){ return oc.indexOf("'" + p + "'") !== -1; })) b.classList.add('saved');
      });
    }
    window._applyUserState = _applyUserState;

    var _SIGNIN_MESSAGES = {
      'auth/popup-blocked': 'Your browser blocked the sign-in window. Allow pop-ups for this site, then tap Sign in again.',
      'auth/operation-not-allowed': 'Google sign-in is not switched on for this site yet. Please tell your teacher.',
      'auth/unauthorized-domain': 'Sign-in is not enabled for this web address yet. Please tell your teacher.',
      'auth/network-request-failed': 'No connection to Google. Check your internet and try again.',
      'auth/web-storage-unsupported': 'This browser blocks sign-in. Open the site in Chrome or Safari instead.',
      'auth/operation-not-supported-in-this-environment': 'Sign-in does not work inside this app. Open the site in Chrome or Safari instead.'
    };
    window.signInWithGoogle = function() {
      if (!window._fb) { alert('Sign-in is still loading. Try again in a moment.'); return; }
      var provider = new firebase.auth.GoogleAuthProvider();
      provider.setCustomParameters({ prompt: 'select_account' });
      window._fb.auth.signInWithPopup(provider).catch(function(e) {
        if (e.code === 'auth/popup-closed-by-user' || e.code === 'auth/cancelled-popup-request') return;
        alert(_SIGNIN_MESSAGES[e.code] || ('Sign-in failed (' + (e.code || e.message) + '). Try again.'));
      });
    };
    window.signOutGoogle = function() {
      if (!window._fb) return;
      if (confirm('Sign out?')) window._fb.auth.signOut();
    };

    function _loadCloudVocab(uid) {
      window._fb.db.collection('users').doc(uid).collection('vocab')
        .get().then(function(snap) {
          var localList = _loadSaved();
          snap.forEach(function(doc) {
            var d = doc.data();
            if (d.phrase && !localList.some(function(x){ return x.phrase === d.phrase; })) {
              localList.push(d);
            }
          });
          _saveSaved(localList);
          _updateBadge();
          _applyUserState(document);
        }).catch(function(){});
    }

    function _loadCloudNotes(uid) {
      window._fb.db.collection('users').doc(uid).collection('notes')
        .get().then(function(snap) {
          snap.forEach(function(doc) { _notesCache[doc.id] = doc.data().text || ''; });
          _applyUserState(document);
        }).catch(function(){});
    }

    // Patch saveVocab to also write/delete in Firestore
    var _origSaveVocab = window.saveVocab;
    window.saveVocab = function(phrase, zh, sample, btn) {
      _origSaveVocab(phrase, zh, sample, btn);
      if (!window._fb) return;
      var user = window._fb.auth.currentUser;
      if (!user) return;
      var docId = phrase.replace(/[^a-zA-Z0-9]/g, '_').slice(0, 80);
      var nowInList = _loadSaved().some(function(x){ return x.phrase === phrase; });
      var ref = window._fb.db.collection('users').doc(user.uid).collection('vocab').doc(docId);
      if (nowInList) {
        ref.set({ phrase: phrase, zh: zh, sample: sample, saved: firebase.firestore.FieldValue.serverTimestamp() }).catch(function(){});
      } else {
        ref.delete().catch(function(){});
      }
    };

    var _origRemoveSaved = window.removeSaved;
    window.removeSaved = function(phrase) {
      _origRemoveSaved(phrase);
      if (!window._fb) return;
      var user = window._fb.auth.currentUser;
      if (!user) return;
      var docId = phrase.replace(/[^a-zA-Z0-9]/g, '_').slice(0, 80);
      window._fb.db.collection('users').doc(user.uid).collection('vocab').doc(docId).delete().catch(function(){});
    };

    // Notes are keyed by the article's permanent id, so they follow it into the library
    window.saveNote = function(noteKey, btn) {
      if (!window._fb) return;
      var user = window._fb.auth.currentUser;
      if (!user) return;
      var sec    = btn ? btn.closest('.article-note-section') : null;
      var area   = sec ? sec.querySelector('.note-textarea') : null;
      var status = sec ? sec.querySelector('.note-status') : null;
      if (!area) return;
      _notesCache[noteKey] = area.value;
      // keep the other copy (card vs full-screen) in step
      document.querySelectorAll('.article-note-section[data-note="' + noteKey + '"] .note-textarea').forEach(function(t){
        if (t !== area) t.value = area.value;
      });
      window._fb.db.collection('users').doc(user.uid).collection('notes').doc(noteKey)
        .set({ text: area.value, updated: firebase.firestore.FieldValue.serverTimestamp() })
        .then(function() {
          if (status) { status.textContent = 'Saved'; setTimeout(function(){ status.textContent = ''; }, 2000); }
        }).catch(function() {
          if (status) status.textContent = 'Could not save. Check your connection and try again.';
        });
    };
  })();
"""

# ── HTML TEMPLATE ────────────────────────────────────────────────────────────

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)" />
  <meta name="theme-color" content="#12131f" media="(prefers-color-scheme: dark)" />
  <meta name="description" content="Real Hong Kong news in English and 中文, written for HKDSE English Paper 2." />
  <meta name="build" content="{build}" />
  <title>HKDSE Daily 每日英語</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Next:wght@400;600;700&family=Gabarito:wght@400..800&family=Noto+Sans+HK:wght@400;500;700;900&display=swap" rel="stylesheet" />
  <style>{css}</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
  <symbol id="i-sound" viewBox="0 0 24 24"><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5zM15.5 9a4.2 4.2 0 0 1 0 6M18 6.5a7.8 7.8 0 0 1 0 11"/></symbol>
  <symbol id="i-save" viewBox="0 0 24 24"><path d="M7 4h10a1 1 0 0 1 1 1v15l-6-4.2L6 20V5a1 1 0 0 1 1-1z"/></symbol>
  <symbol id="i-print" viewBox="0 0 24 24"><path d="M7 9V4h10v5M7 17H5a1 1 0 0 1-1-1v-6a1 1 0 0 1 1-1h14a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1h-2M7 14h10v6H7z"/></symbol>
  <symbol id="i-share" viewBox="0 0 24 24"><path d="M12 15V4M8 7.5 12 4l4 3.5M6 11.5H5V20h14v-8.500h-1"/></symbol>
  <symbol id="i-right" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>
  <symbol id="i-left" viewBox="0 0 24 24"><path d="M19 12H5M11 6l-6 6 6 6"/></symbol>
  <symbol id="i-close" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></symbol>
  <symbol id="i-home" viewBox="0 0 24 24"><path d="M4 11.500 12 4.500l8 7V20h-5.500v-5.500h-5V20H4z"/></symbol>
  <symbol id="i-grid" viewBox="0 0 24 24"><path d="M4.500 4.500h6v6h-6zM13.500 4.500h6v6h-6zM4.500 13.500h6v6h-6zM13.500 13.500h6v6h-6z"/></symbol>
  <symbol id="i-user" viewBox="0 0 24 24"><path d="M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4.500 20.500c.8-3.700 3.800-5.500 7.500-5.500s6.700 1.800 7.500 5.500"/></symbol>
</defs></svg>

<header class="site-header">
  <div class="wrap topbar-inner">
    <a class="logo" href="./" onclick="filterCards('all'); return false" aria-label="HKDSE Daily, home">HKDSE Daily<span class="logo-zh" lang="zh-Hant">每日英語</span></a>
    <div class="topbar-right">
      <div class="topbar-date"><strong id="today-date"></strong></div>
      <button class="btn" id="btn-topics" aria-expanded="false" aria-controls="topic-nav" onclick="toggleTopics()"><svg class="ico" aria-hidden="true"><use href="#i-grid"/></svg>Topics</button>
      <button class="btn" onclick="toggleSavedPanel()"><svg class="ico" aria-hidden="true"><use href="#i-save"/></svg>My Words <span class="saved-count-badge" id="saved-count-badge"></span></button>
      <button id="auth-login-btn" class="btn btn-main" onclick="signInWithGoogle()" title="Sign in with Google to keep your words and notes on every device">Sign in</button>
      <div id="auth-user-pill" class="auth-user-pill" role="button" tabindex="0" onclick="signOutGoogle()" title="Sign out">
        <span class="auth-avatar" aria-hidden="true"></span>
        <span class="auth-user-name"></span>
      </div>
    </div>
  </div>
  <nav class="wrap themes" aria-label="Themes"><div class="theme-list">{theme_row}</div>
    <button class="theme theme-more" id="btn-more" aria-expanded="false" aria-controls="topic-nav" onclick="toggleTopics()"><svg class="ico" aria-hidden="true"><use href="#i-grid"/></svg>More topics</button></nav>
  <nav class="topic-nav" id="topic-nav" aria-label="All topics"><div class="wrap topic-inner">{topic_nav}</div></nav>
</header>

<!-- MY WORDS -->
<div class="saved-panel-overlay" id="saved-panel-overlay" onclick="if(event.target===this)toggleSavedPanel()">
  <div class="saved-panel" role="dialog" aria-modal="true" aria-labelledby="saved-title">
    <div class="saved-panel-head">
      <div class="saved-panel-top"><span class="saved-panel-title" id="saved-title">My Words</span>
        <button class="mini saved-panel-close" onclick="toggleSavedPanel()" aria-label="Close"><svg class="ico" aria-hidden="true"><use href="#i-close"/></svg></button></div>
      <div class="saved-panel-actions">
        <button class="btn" onclick="printSavedVocab()"><svg class="ico" aria-hidden="true"><use href="#i-print"/></svg>Print or save PDF</button>
        <button class="btn" onclick="clearSaved()">Clear all</button>
      </div>
    </div>
    <div class="saved-panel-body" id="saved-panel-body"></div>
  </div>
</div>

<!-- SHARE -->
<div class="share-sheet" id="share-sheet" hidden onclick="if(event.target===this)closeShare()">
  <div class="share-box" role="dialog" aria-modal="true" aria-labelledby="share-head">
    <div class="share-label">Share this article</div>
    <div class="share-head" id="share-head"></div>
    <div class="share-grid" id="share-grid"></div>
    <div class="share-status" id="share-status" aria-live="polite"></div>
    <button class="share-close" onclick="closeShare()">Close</button>
  </div>
</div>

<!-- READING VIEW -->
<div class="full-overlay" id="full-overlay" role="dialog" aria-modal="true" aria-labelledby="full-headline" tabindex="-1">
  <div class="full-overlay-inner">
    <div class="full-overlay-topbar">
      <button class="full-close-btn" onclick="closeFull()"><svg class="ico" aria-hidden="true"><use href="#i-left"/></svg>Back</button>
      <div class="lang-switch" role="group" aria-label="Language">
        <button class="on" data-lang="both" onclick="setLang('both', this)">Both</button>
        <button data-lang="en" onclick="setLang('en', this)">English</button>
        <button data-lang="zh" onclick="setLang('zh', this)" lang="zh-Hant">中文</button>
      </div>
    </div>
    <div class="full-head">
      <div class="full-cover" id="full-cover"></div>
      <div><h1 class="full-headline" id="full-headline"></h1>
        <div class="full-meta meta" id="full-meta"></div></div>
    </div>
    <div class="full-body" id="full-body"></div>
  </div>
</div>
<div class="wordpop" id="wordpop" role="tooltip"></div>

<main class="mag">
  <h1 class="mag-h2 topic-only" id="topic-title"></h1>
  {hero}

  <section class="mag-section feat">
    <div class="mag-head home-only"><h2 class="mag-h2">Featured stories</h2></div>
    <div class="mag-grid">{featured}
    </div>
  </section>

  <div class="mag-split">
    <section class="mag-section">
      <div class="mag-head home-only"><h2 class="mag-h2">The latest</h2></div>
      {latest}
    </section>
    <aside class="home-only">{trending}</aside>
  </div>

  {trends_main}
  {library}
</main>

<nav class="tabbar" aria-label="App navigation">
  <button class="tab on" id="tab-home" onclick="tabTo('home')"><svg class="ico" aria-hidden="true"><use href="#i-home"/></svg><span>Home</span></button>
  <button class="tab" id="tab-topics" onclick="tabTo('topics')"><svg class="ico" aria-hidden="true"><use href="#i-grid"/></svg><span>Topics</span></button>
  <button class="tab" onclick="tabTo('vocab')"><svg class="ico" aria-hidden="true"><use href="#i-save"/></svg><span>My Words</span></button>
  <button class="tab" id="tab-me" onclick="tabTo('me')"><svg class="ico" aria-hidden="true"><use href="#i-user"/></svg><span>Sign in</span></button>
</nav>
<footer class="mag-footer">
  <div class="wrap mag-footer-inner">
    <div><span class="logo">HKDSE Daily<span class="logo-zh" lang="zh-Hant">每日英語</span></span>
      <p>Real Hong Kong news, written for HKDSE English Paper 2. Every article in English and 中文, with vocabulary, phrases and essay angles.</p></div>
    <div class="mag-footer-tips"><b>How to use</b><span>Tap a highlighted phrase to see what it means.</span><span>Tap the speaker to hear it, the bookmark to save it.</span><span>Print any article for revision.</span></div>
  </div>
  <div class="wrap mag-footer-small">For educational use only</div>
</footer>

<!-- Firebase SDKs (compat version — works without bundler) -->
<script src="https://www.gstatic.com/firebasejs/10.12.2/firebase-app-compat.js" defer></script>
<script src="https://www.gstatic.com/firebasejs/10.12.2/firebase-auth-compat.js" defer></script>
<script src="https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore-compat.js" defer></script>
<script>{js}</script>
</body>
</html>"""


# ── MAGAZINE HOMEPAGE (layout modelled on the user's reference designs) ─────

def _read_time(a: dict) -> str:
    words = len(re.sub(r"<[^>]+>", " ", a.get("summary_html", "")).split())
    return f"{max(1, round(words / 200))} min read"


def _cat_label(a: dict) -> str:
    return _TAG_META.get(_first_cat(a), ("", "News"))[1]


# ── ARTICLE SLIDES (Instagram-carousel style: Cover / Background / Both sides /
#    Vocabulary / Further thought). Built from text, so always sharp and correct.

def _plain(html: str) -> str:
    t = re.sub(r'<span class="tip">.*?</span></span>', "", html or "", flags=re.S)
    return " ".join(re.sub(r"<[^>]+>", " ", t).split())


def _paras(html: str) -> list[str]:
    return [_plain(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", html or "", flags=re.S) if _plain(p)]


def _first_sentence(text: str, lang: str = "en") -> str:
    """First sentence, trimmed so it fits on a slide (≈26 words / 60 characters)."""
    if lang == "zh":
        m = re.match(r"(.+?[。！？])", text)
        t = m.group(1) if m else text
        return t if len(t) <= 62 else t[:60].rstrip("，、；") + "……"
    m = re.match(r"(.+?[.!?])(\s|$)", text)
    t = m.group(1) if m else text
    words = t.split()
    return t if len(words) <= 26 else " ".join(words[:24]).rstrip(",;") + "…"


def _mark(text: str, phrase: str, cls: str) -> str:
    """Colour the key phrase inside a sentence (HTML-escaped)."""
    import html as _h
    t = _h.escape(text)
    if phrase:
        p = _h.escape(phrase)
        i = t.lower().find(p.lower())
        if i >= 0:
            return t[:i] + f'<span class="{cls}">' + t[i:i + len(p)] + "</span>" + t[i + len(p):]
    return t


def _slide_data(a: dict) -> dict:
    """Use the routine's 'slides' field; fall back to the article text for older items."""
    s = dict(a.get("slides") or {})
    en_p, zh_p = _paras(a.get("summary_html", "")), _paras(a.get("summary_zh_html", ""))
    bw = [_plain(m) for m in re.findall(r'<span class="bw">(.*?)<span class="tip">', a.get("summary_html", ""), flags=re.S)]
    if not s.get("background_en") and en_p:
        s["background_en"] = _first_sentence(en_p[0])
        s["background_zh"] = _first_sentence(zh_p[0], "zh") if zh_p else ""
        s["background_hl"] = next((b for b in bw if b.lower() in s["background_en"].lower()), "")
    if not s.get("analysis_en") and len(en_p) > 1:
        s["analysis_en"] = _first_sentence(en_p[1])
        s["analysis_zh"] = _first_sentence(zh_p[1], "zh") if len(zh_p) > 1 else ""
        s["analysis_hl"] = next((b for b in bw if b.lower() in s["analysis_en"].lower()), "")
    if not s.get("vocab5"):
        s["vocab5"] = [{"en": v.get("phrase", ""), "zh": v.get("zh", "")} for v in a.get("vocab", [])[:5]]
    if not s.get("topic_en"):
        s["topic_en"] = (a.get("cover_text") or {}).get("en") or a.get("headline", "")
    return s


def _h_esc(t: str) -> str:
    import html as _h
    return _h.escape(t or "")


# ── COVER TILES + PAGE BLOCKS ────────────────────────────────────────────────

def _banner_photo(a: dict):
    """Text-free photo for this article: covers/banner/<id>.jpg (preferred) or the AI cover's photo."""
    for rel in (f"covers/banner/{a.get('id')}.jpg", f"covers/bg/{a.get('id')}.jpg"):
        if os.path.exists(rel):
            return rel
    return None


def _tile(a: dict, eager: bool = False) -> str:
    """Cover: the article's photo if it has one, otherwise its Chinese cover headline
    (cover_text) set in large type on the topic colour, with zh_hl highlighted."""
    photo = _banner_photo(a)
    cls = f"tile c-{_first_cat(a)}"
    if photo:
        return f'<div class="{cls}"><img src="{photo}" alt="" loading="{"eager" if eager else "lazy"}"></div>'
    ct = a.get("cover_text") or {}
    lines = [l for l in ct.get("zh_title", []) if l] or [_cat_label(a)]
    width = max(sum(1 if ord(c) > 0x2E80 else 0.6 for c in l) for l in lines)
    hl, done, rows = ct.get("zh_hl", ""), False, ""
    for l in lines:
        if hl and not done and hl in l:
            i, done = l.index(hl), True
            row = f"{_h_esc(l[:i])}<mark>{_h_esc(hl)}</mark>{_h_esc(l[i + len(hl):])}"
        else:
            row = _h_esc(l)
        rows += f'<span class="tile-l">{row}</span>'
    small = f'<span class="tile-s">{_h_esc(ct["zh_sub"])}</span>' if ct.get("zh_sub") else ""
    return f'<div class="{cls}" lang="zh-Hant"><div class="tile-type" style="--n:{max(width, 4) + 0.45:.2f}">{rows}{small}</div></div>'


def _brief_html(a: dict) -> str:
    """The story in brief: what happened, why it matters, both sides, five words."""
    s = _slide_data(a)

    def part(key: str, en: str, zh: str) -> str:
        if not s.get(f"{key}_en"):
            return ""
        z = s.get(f"{key}_zh", "")
        return (f'<div><h2>{en} <span lang="zh-Hant">{zh}</span></h2>'
                f'<p class="en">{_mark(s[f"{key}_en"], s.get(f"{key}_hl", ""), "key")}</p>'
                + (f'<p class="zh" lang="zh-Hant">{_h_esc(z)}</p>' if z else "") + "</div>")

    words = "".join(f'<li><span>{_h_esc(v.get("en", ""))}<i lang="zh-Hant">{_h_esc(v.get("zh", ""))}</i></span>{_say_btn(v.get("en", ""))}</li>'
                    for v in s.get("vocab5", [])[:5])
    return ('<div class="brief">'
            + part("background", "What happened", "事件背景") + part("analysis", "Why it matters", "事件分析")
            + part("support", "For", "支持") + part("oppose", "Against", "反對")
            + (f'<div class="brief-words"><h2>Five words to know first <span lang="zh-Hant">必學詞彙</span></h2><ul>{words}</ul></div>' if words else "")
            + "</div>")


def _think_html(a: dict) -> str:
    s = _slide_data(a)
    if not s.get("question_en"):
        return ""
    return (f'<div class="think"><h2>Think about it <span lang="zh-Hant">延伸思考</span></h2>'
            f'<p class="en">{_h_esc(s["question_en"])}</p><p class="zh" lang="zh-Hant">{_h_esc(s.get("question_zh", ""))}</p></div>')


def _hidden_body(a: dict, uid: str) -> str:
    """Full article (EN + 中文 + notes + actions) loads on demand from a/<uid>.html."""
    _FRAGMENTS[uid] = (
        _brief_html(a)
        + _bilingual_html(a.get("summary_html", ""), a.get("summary_zh_html", ""), "news-body")
        + _think_html(a)
        + _study_notes_html(a, uid)
        + _actions_html(uid)
    )
    photo = a.get("cover") or _banner_photo(a)      # the finished poster is shown whole in the article
    attr = f' data-photo="{photo}"' if photo and os.path.exists(photo) else ""
    return f'<div id="body-{uid}" data-src="a/{uid}.html"{attr} hidden></div>'


def _open_link(uid: str, text: str) -> str:
    return f'<a href="#{uid}" onclick="return openLink(event,\'{uid}\')">{text}</a>'


def _cats(a: dict) -> str:
    return " ".join((a.get("category") or "social").split())


def _meta_html(a: dict, uid: str) -> str:
    return (f'<div class="meta" id="meta-{uid}"><span class="topic c-{_first_cat(a)}">{_cat_label(a)}</span>'
            f'<span class="src">{a.get("source_name", "")}</span><span>{_nice_date(a.get("date", ""))}</span></div>')


def build_today(today: list[dict], countdown: str) -> str:
    """Top of the homepage: the lead story, the day's other stories and the exam countdown."""
    a, uid = today[0], today[0].get("id")
    also = "".join(f"""
        <article class="story" data-cat="{_cats(o)}">{_tile(o)}
          <div><h3 class="story-t" id="hl-{o.get('id')}">{_open_link(o.get('id'), o.get('headline', ''))}</h3>
          {_meta_html(o, o.get('id'))}</div>
          {_hidden_body(o, o.get('id'))}
        </article>""" for o in today[1:4])
    return f"""
  <section class="today" aria-label="Today's stories">
    <article class="story lead c-{_first_cat(a)}" data-cat="{_cats(a)}">{_tile(a, True)}
      <div class="lead-text">
        <h1 class="story-t" id="hl-{uid}">{_open_link(uid, a.get('headline', ''))}</h1>
        <p class="excerpt">{_excerpt(a.get('summary_html', ''), 30)}</p>
        {_meta_html(a, uid)}
        <span class="btn" aria-hidden="true">Read the story{_ico('right')}</span>
      </div>
      {_hidden_body(a, uid)}
    </article>
    <div class="today-side">
      <div class="also">{also}
      </div>
      <div class="home-only">{countdown}</div>
    </div>
  </section>"""


def _list_item(a: dict) -> str:
    uid = a.get("id")
    return f"""
      <article class="story mag-list-item" data-cat="{_cats(a)}">{_tile(a)}
        <div class="mag-list-text">
          <h3 class="story-t" id="hl-{uid}">{_open_link(uid, a.get('headline', ''))}</h3>
          <p class="excerpt">{_excerpt(a.get('summary_html', ''), 26)}</p>
          {_meta_html(a, uid)}
        </div>
        {_hidden_body(a, uid)}
      </article>"""


def _grid_card(a: dict) -> str:
    uid = a.get("id")
    return f"""
      <article class="story mag-card" data-cat="{_cats(a)}">{_tile(a)}
        <h3 class="story-t" id="hl-{uid}">{_open_link(uid, a.get('headline', ''))}</h3>
        {_meta_html(a, uid)}
        {_hidden_body(a, uid)}
      </article>"""


def build_theme_row(articles: list[dict], trends: list[dict]) -> str:
    """Row of themes under the logo on laptops and tablets."""
    have = {c for a in articles for c in _cats(a).split()}
    items = ['<button class="theme active" data-cat="all" onclick="filterCards(\'all\')">Home</button>']
    order = ["school", "tech"] + [c for c in _CAT_ORDER if c not in ("school", "tech")]
    for cat in order:
        if cat in have:
            items.append(f'<button class="theme c-{cat}" data-cat="{cat}" onclick="filterCards(\'{cat}\')">{_TAG_META.get(cat, ("", cat))[1]}</button>')
    if trends:
        items.insert(3, '<button class="theme" style="--c:#e0a800;--cf:#15172b" data-cat="trends" onclick="filterCards(\'trends\')">Trending</button>')
    return "".join(items)


def build_topic_nav(articles: list[dict], trends: list[dict]) -> str:
    counts: dict[str, int] = {}
    for a in articles:
        for c in set(_cats(a).split()):
            counts[c] = counts.get(c, 0) + 1
    items = ['<button class="line-stop active" data-cat="all" onclick="filterCards(\'all\')">Home</button>']
    if trends:
        items.append(f'<button class="line-stop" style="--c:#e0a800" data-cat="trends" onclick="filterCards(\'trends\')">Trending<span class="n">{len(trends)}</span></button>')
    for cat in _CAT_ORDER:
        if counts.get(cat):
            items.append(f'<button class="line-stop c-{cat}" data-cat="{cat}" onclick="filterCards(\'{cat}\')">'
                         f'{_TAG_META.get(cat, ("", cat))[1]}<span class="n">{counts[cat]}</span></button>')
    return "".join(items)


def build_trending(trends: list[dict]) -> str:
    rows = "".join(
        f'<div class="story trend-row"><h3 class="story-t">{_open_link(t.get("id"), _strip_emoji(_plain(t.get("headline", ""))))}</h3>'
        f'<div class="meta"><span>{_nice_date(t.get("date", ""))}</span><span>4 essay angles</span></div></div>'
        for t in trends[:5]
    )
    return (f'<div class="trending-box"><div class="mag-head"><h2 class="mag-h2">Trending</h2></div>{rows}'
            f'<button class="see-all" onclick="filterCards(\'trends\')">See all trends{_ico("right")}</button></div>')


ARCHIVE_FILE = "archive.json"
_CAT_ORDER = ["tech", "school", "env", "hk", "pop", "social", "econ", "health",
              "global", "urban", "law", "career", "sports", "arts", "family"]


def load_archive(path: str = ARCHIVE_FILE) -> dict:
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            arc = json.load(f)
    else:
        arc = {}
    arc.setdefault("articles", [])
    arc.setdefault("trends", [])
    return arc


def save_archive(arc: dict, path: str = ARCHIVE_FILE) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(arc, f, ensure_ascii=False, indent=1)


def _item_id(prefix: str, headline: str) -> str:
    import hashlib
    return prefix + hashlib.md5(headline.strip().lower().encode()).hexdigest()[:8]


def merge_into_archive(arc: dict, data: dict, day: str) -> dict:
    """Add a day's articles/trends to the archive (skips duplicates by headline or URL)."""
    have_hl  = {a.get("headline", "").strip().lower() for a in arc["articles"]}
    have_url = {a.get("source_url") for a in arc["articles"] if a.get("source_url")}
    for a in data.get("articles", []):
        hl = a.get("headline", "").strip().lower()
        if not hl or hl in have_hl or (a.get("source_url") and a["source_url"] in have_url):
            continue
        a["date"] = day
        a["id"] = _item_id("a", hl)
        arc["articles"].append(a)
        have_hl.add(hl)
    have_t = {t.get("headline", "").strip().lower() for t in arc["trends"]}
    for t in data.get("trends", []):
        hl = t.get("headline", "").strip().lower()
        if not hl or hl in have_t:
            continue
        t["date"] = day
        t["id"] = _item_id("t", hl)
        arc["trends"].append(t)
        have_t.add(hl)
    if data.get("exam_date"):
        arc["exam_date"] = data["exam_date"]
    return arc


def apply_backfill(arc: dict, patch: dict) -> int:
    """patch = {"<id>": {field: value, ...}} — overwrites fields and clears needs_backfill."""
    n = 0
    for item in arc["articles"] + arc["trends"]:
        upd = patch.get(item.get("id"))
        if upd:
            item.update(upd)
            item.pop("needs_backfill", None)
            n += 1
    return n



def _sorted_newest(items: list[dict]) -> list[dict]:
    # stable sort: newest date first, original order kept within a day
    return sorted(items, key=lambda x: x.get("date", ""), reverse=True)


def build_page(data: dict) -> str:
    """Assemble the magazine-style homepage. `data` is the archive."""
    exam_date, _, is_estimated = get_next_exam_date()
    raw_exam = data.get("exam_date")
    if raw_exam and raw_exam != "null":
        try:
            found = date.fromisoformat(raw_exam)
            if found > date.today():
                exam_date, is_estimated = found, False
        except ValueError:
            pass

    articles = data.get("articles", [])
    newest = _sorted_newest(articles)
    latest = newest[0].get("date", "") if newest else ""
    today = [a for a in articles if a.get("date", "") == latest]
    older = [a for a in newest if a.get("date", "") != latest]

    hero = build_today(today, build_countdown_widget_html(exam_date, is_estimated)) if today else ""
    extra = today[4:]                      # a normal day has 4 stories; any more join the featured grid
    featured = (extra + older)[:8]
    latest_list = (extra + older)[8:14]
    rest = (extra + older)[14:]

    library_html = ""
    for cat in _CAT_ORDER:
        items = [a for a in rest if _first_cat(a) == cat]
        if not items:
            continue
        lbl = _TAG_META.get(cat, ("", cat))[1]
        library_html += f"""
  <section class="mag-section lib">
    <div class="mag-head"><h2 class="mag-h2">{lbl}</h2>
      <button class="see-all home-only" onclick="filterCards('{cat}')">See all<span class="ico-r">{_ico('right')}</span></button></div>
    <div class="mag-grid">{''.join(_grid_card(a) for a in items)}
    </div>
  </section>"""

    trends = _sorted_newest(data.get("trends", []))

    return HTML_TEMPLATE.format(
        css=CSS,
        js=JS,
        topic_nav=build_topic_nav(articles, trends),
        theme_row=build_theme_row(articles, trends),
        hero=hero,
        featured="".join(_grid_card(a) for a in featured),
        latest="".join(_list_item(a) for a in latest_list),
        trending=build_trending(trends),
        trends_main=build_trend_main_html(trends),
        library=library_html,
        build=str(int(time.time())),
    )


def _write_index(arc: dict) -> None:
    _FRAGMENTS.clear()
    html = build_page(arc)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)
    os.makedirs("a", exist_ok=True)
    for old in os.listdir("a"):
        if old.endswith(".html") and old[:-5] not in _FRAGMENTS:
            os.remove(os.path.join("a", old))
    for uid, frag in _FRAGMENTS.items():
        with open(os.path.join("a", f"{uid}.html"), "w", encoding="utf-8") as f:
            f.write(frag)
    print(f"✅ Built {OUTPUT_FILE}: {len(arc['articles'])} articles, {len(arc['trends'])} trends")


def cli() -> bool:
    """Archive workflow used by the cloud routine and GitHub Actions.
       --merge data.json [YYYY-MM-DD]   add a day's content to archive.json and rebuild
       --backfill patch.json            apply fixes to old items and rebuild
       --covers                         fetch missing cover photos and rebuild
       --build                          rebuild index.html from archive.json
    """
    args = sys.argv[1:]
    if not args:
        return False
    arc = load_archive()
    if args[0] == "--merge":
        with open(args[1], encoding="utf-8") as f:
            data = json.load(f)
        from datetime import timezone, timedelta
        day = args[2] if len(args) > 2 else datetime.now(timezone(timedelta(hours=8))).date().isoformat()
        merge_into_archive(arc, data, day)
    elif args[0] == "--backfill":
        with open(args[1], encoding="utf-8") as f:
            print("  patched", apply_backfill(arc, json.load(f)), "items")
    elif args[0] != "--build":
        print(cli.__doc__)
        sys.exit(2)
    save_archive(arc)
    _write_index(arc)
    return True


def main() -> None:
    if cli():
        return
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("❌  ANTHROPIC_API_KEY is not set.")
        print("    Export it:  export ANTHROPIC_API_KEY=sk-ant-...")
        sys.exit(1)

    print("🚀 HKDSE Daily Brief Generator")
    print(f"   {datetime.now().strftime('%A, %d %B %Y')}")
    print()

    data = generate_content()
    n_art   = len(data.get("articles", []))
    n_trend = len(data.get("trends",   []))
    print(f"  ✓ Content: {n_art} articles, {n_trend} trends")

    print("  🏗  Building HTML…")
    html = build_page(data)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\n✅ Saved → {OUTPUT_FILE}")
    print(f"   Open:  start {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
