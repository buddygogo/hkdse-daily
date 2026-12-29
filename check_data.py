#!/usr/bin/env python3
"""
Quality gate for new content. Run before merging into archive.json.

    python check_data.py data.json          # a new day's content
    python check_data.py --backfill patch.json

Fails (exit 1) and lists every problem if:
  - an article/trend lacks a Traditional Chinese translation (summary_zh_html)
  - a phrase or vocab item repeats one already used anywhere in the archive,
    in another item of the same batch, or copies the prompt's example phrases
  - a social trend reuses writing-angle labels already used by another trend
  - counts are below the minimums
  - the independent checker (review.json) has not passed a story: see routine/content_rules.md
  - a story names political people or subjects, or covers something already removed from the site
"""
import hashlib
import json
import re
import sys

ARCHIVE = "archive.json"

# Copied from old prompt examples — never acceptable again
BANNED = {
    "it is widely argued that", "critics contend that", "nevertheless", "by the same token",
    "play a pivotal role in", "digital literacy", "foster critical thinking",
    "psychological appeal", "social media influence", "consumer culture",
    "it is widely reported that",
}
MIN_VOCAB, MIN_PHRASES, MIN_ANGLES = 10, 10, 3
CJK = re.compile(r"[一-鿿]")
BW = re.compile(r'<span class="bw">')
BWZ = re.compile(r'<span class="bwz">')


def pair_errors(item, name):
    """Every highlighted English phrase needs its Chinese partner, in the same order."""
    en_n = len(BW.findall(item.get("summary_html", "")))
    zh_n = len(BWZ.findall(item.get("summary_zh_html", "")))
    if en_n and zh_n != en_n:
        return [f"[{name}] English has {en_n} highlighted phrases but the Chinese has {zh_n} "
                f'<span class="bwz">…</span> marks — mark the Chinese translation of each one, in the same order']
    return []


# Safety net behind the checker: stories about these subjects never belong on the site.
# (Everyday policy is fine, as long as it is told without politicians.)
POLITICAL = re.compile(
    r"\b(Xi Jinping|John Lee|Carrie Lam|Eric Chan|Paul Chan|Chris Tang|Paul Lam|Regina Ip|Trump|Putin|Zelensky?y|Netanyahu"
    r"|election|electoral|ballot|LegCo|Legislative Council|lawmakers?|legislators?"
    r"|district council(?:lors?)?|political part(?:y|ies)|democrats?|pro-democracy|pro-Beijing|activists?|dissidents?|protest(?:s|ers?)"
    r"|national security|sedition|subversion|secession|sovereignty|patriot(?:s|ic|ism)|one country, two systems|national rejuvenation"
    r"|national education|Taiwan|Palestin\w+|Israel\w*|Gaza|Ukrain\w+|(?:economic|trade|US|international) sanctions?|geopolitic\w*|duty visit|Politburo|Communist Party)\b")
UNSUITABLE = re.compile(
    r"\b(suicid\w*|self-harm|murder\w*|rape[ds]?|sexual(?:ly)? (?:assault\w*|abuse\w*|offen[cs]e\w*)|porn\w*|prostitut\w*"
    r"|swear(?:s|ing)|curs(?:es|ed|ing)|cocaine|ketamine|heroin|cannabis|Mark Six|casino)\b", re.I)
REVIEW = "review.json"
MIN_SCORE = 4
TOPICS = {"tech", "school", "env", "hk", "pop", "social", "econ", "health", "global", "urban", "law", "career", "sports",
          "arts", "family"}


def plain(h: str) -> str:
    h = re.sub(r'<span class="tip">.*?</span></span>', "", h or "", flags=re.S)
    return re.sub(r"<[^>]+>", "", h)


def item_text(it: dict) -> str:
    """Everything a student can read in this item, in English."""
    sl = it.get("slides") or {}
    return " ".join([plain(it.get("headline")), plain(it.get("summary_html")), (it.get("cover_text") or {}).get("en", "")]
                    + [str(v) for k, v in sl.items() if k.endswith("_en")]
                    + [c.get("label", "") + " " + c.get("text", "") for c in it.get("causes", [])]
                    + [v.get("phrase", "") + " " + v.get("sample", "") for v in it.get("vocab", [])]
                    + [v.get("en", "") + " " + v.get("sample", "") for v in it.get("phrases", [])])


def fingerprint(text: str) -> str:
    return hashlib.md5((text or "").strip().lower().encode()).hexdigest()[:12]


def content_errors(items, archive, review_path=REVIEW):
    """The publishing gate. generate.py --merge calls this too, so it cannot be skipped."""
    errs = []
    try:
        with open(review_path, encoding="utf-8") as f:
            reviews = {r["headline"].strip().lower(): r for r in json.load(f)}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        reviews = {}
        errs.append(f"{review_path} is missing or not valid: the independent checker must review every story first "
                    "(routine/daily.md, step 5)")
    gone = set(archive.get("removed", []))      # fingerprints of headlines and links taken off the site
    for it in items:
        hl = it.get("headline", "")
        name, rv = hl[:60], reviews.get(hl.strip().lower())
        if fingerprint(hl) in gone or (it.get("source_url") and fingerprint(it["source_url"]) in gone):
            errs.append(f"[{name}] was removed from the site before: choose another story")
        if reviews and not rv:
            errs.append(f"[{name}] has not been reviewed by the checker")
        elif rv:
            if rv.get("political") is not False or rv.get("inappropriate") is not False:
                errs.append(f"[{name}] checker did not clear it as non-political and suitable: replace the story")
            if not isinstance(rv.get("score"), (int, float)) or rv["score"] < MIN_SCORE:
                errs.append(f"[{name}] checker score {rv.get('score')} (needs {MIN_SCORE}+): replace the story")
            if len(str(rv.get("dse_question") or "").split()) < 6:
                errs.append(f"[{name}] checker gave no DSE question this story helps with: replace the story")
        if it.get("cover_text"):
            ce = it.get("cover_en") or ""
            if not 2 <= len(ce.split()) <= 4 or len(ce) > 30:
                errs.append(f"[{name}] cover_en must be a 2-4 word English phrase (max 30 characters)")
            if rv and rv.get("cover_ok") is not True:
                errs.append(f"[{name}] checker has not passed the English cover phrase (cover_ok)")
        text = item_text(it)
        for rx, why in ((POLITICAL, "political"), (UNSUITABLE, "unsuitable")):
            hit = sorted({m.group(0) for m in rx.finditer(text)})
            if hit:
                errs.append(f"[{name}] {why} wording found ({', '.join(hit[:5])}): replace the story, or reword it "
                            "if this is only a passing mention")
    return errs


def norm(t: str) -> str:
    t = re.sub(r"<[^>]+>", "", t or "").lower()
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return " ".join(t.split())


def used_sets(items, skip_ids=()):
    phrases, vocab, angles = {}, {}, {}
    for it in items:
        if it.get("id") in skip_ids or it.get("needs_backfill"):
            continue  # old items that are about to be rewritten don't count
        name = it.get("headline", "")[:50]
        for p in it.get("phrases", []):
            phrases.setdefault(norm(p.get("en")), name)
        for v in it.get("vocab", []):
            vocab.setdefault(norm(v.get("phrase")), name)
        for c in it.get("causes", []):
            angles.setdefault(norm(c.get("label")), name)
    return phrases, vocab, angles


def check(articles, trends, archive, skip_ids=()):
    errs = []
    phrases, vocab, angles = used_sets(archive["articles"] + archive["trends"], skip_ids)

    for a in articles:
        name = a.get("headline", a.get("id", "?"))[:60]
        zh = a.get("summary_zh_html", "")
        if len(CJK.findall(zh)) < 200:
            errs.append(f"[{name}] summary_zh_html missing or too short (need a full Traditional Chinese translation)")
        errs += pair_errors(a, name)
        if len((a.get("image_scene") or "").split()) < 15:
            errs.append(f"[{name}] image_scene missing or too short (describe literally what the cover picture shows, 40–70 words)")
        sl = a.get("slides") or {}
        need = ["topic_en", "background_en", "background_zh", "support_en", "support_zh", "oppose_en", "oppose_zh", "question_en", "question_zh"]
        miss = [k for k in need if not sl.get(k)]
        if miss:
            errs.append(f"[{name}] slides missing: {', '.join(miss)}")
        for k in ("background", "analysis", "support", "oppose", "question"):
            hl, en = sl.get(k + "_hl"), sl.get(k + "_en", "")
            if hl and hl.lower() not in en.lower():
                errs.append(f"[{name}] slides.{k}_hl must appear inside slides.{k}_en")
            if len(en.split()) > 30:
                errs.append(f"[{name}] slides.{k}_en is too long for a slide (max 25 words)")
        if len(sl.get("vocab5", [])) < 5:
            errs.append(f"[{name}] slides.vocab5 needs 5 items")
        ct = a.get("cover_text") or {}
        if not ct.get("zh_title") or not ct.get("en"):
            errs.append(f"[{name}] cover_text missing (needs zh_title and en)")
        elif ct.get("zh_hl") and not any(ct["zh_hl"] in ln for ln in ct["zh_title"]):
            errs.append(f"[{name}] cover_text.zh_hl must appear inside one of the zh_title lines")
        elif any(len(ln) > 9 for ln in ct["zh_title"]):
            errs.append(f"[{name}] cover_text.zh_title lines must be ≤8 characters each")
        ps, vs = a.get("phrases", []), a.get("vocab", [])
        if len(ps) < MIN_PHRASES:
            errs.append(f"[{name}] only {len(ps)} phrases (need {MIN_PHRASES}+)")
        if len(vs) < MIN_VOCAB:
            errs.append(f"[{name}] only {len(vs)} vocab items (need {MIN_VOCAB}+)")
        for p in ps:
            k = norm(p.get("en"))
            if k in BANNED:
                errs.append(f"[{name}] phrase '{p.get('en')}' is a banned stock example — write a topic-specific one")
            elif k in phrases:
                errs.append(f"[{name}] phrase '{p.get('en')}' already used in '{phrases[k]}'")
            phrases.setdefault(k, name)
        for v in vs:
            k = norm(v.get("phrase"))
            if k in BANNED:
                errs.append(f"[{name}] vocab '{v.get('phrase')}' is a banned stock example")
            elif k in vocab:
                errs.append(f"[{name}] vocab '{v.get('phrase')}' already used in '{vocab[k]}'")
            vocab.setdefault(k, name)

    for t in trends:
        name = t.get("headline", t.get("id", "?"))[:60]
        if len(CJK.findall(t.get("summary_zh_html", ""))) < 80:
            errs.append(f"[trend {name}] summary_zh_html missing or too short")
        if len(CJK.findall(t.get("headline_zh", ""))) < 4:
            errs.append(f"[trend {name}] headline_zh missing (the Chinese headline shown in the Trending box)")
        errs += pair_errors(t, "trend " + name)
        if len(t.get("vocab", [])) < 8 or len(t.get("phrases", [])) < 8:
            errs.append(f"[trend {name}] needs 8+ vocab and 8+ phrases (same toolkit as articles)")
        for c in t.get("causes", []):
            if not c.get("label_zh") or len(CJK.findall(c.get("text_zh", ""))) < 20:
                errs.append(f"[trend {name}] angle '{c.get('label')}' needs label_zh and a full text_zh translation")
        for v in t.get("vocab", []):
            k = norm(v.get("phrase"))
            if k in vocab:
                errs.append(f"[trend {name}] vocab '{v.get('phrase')}' already used in '{vocab[k]}'")
            vocab.setdefault(k, name)
        for ph in t.get("phrases", []):
            k = norm(ph.get("en"))
            if k in BANNED or k in phrases:
                errs.append(f"[trend {name}] phrase '{ph.get('en')}' is a stock or repeated phrase")
            phrases.setdefault(k, name)
        cs = t.get("causes", [])
        if len(cs) < MIN_ANGLES:
            errs.append(f"[trend {name}] only {len(cs)} writing angles (need {MIN_ANGLES}+)")
        for c in cs:
            k = norm(c.get("label"))
            if k in BANNED:
                errs.append(f"[trend {name}] angle '{c.get('label')}' is a banned stock label — name the specific angle")
            elif k in angles:
                errs.append(f"[trend {name}] angle '{c.get('label')}' already used in '{angles[k]}'")
            angles.setdefault(k, name)
            if len((c.get("text") or "").split()) < 25:
                errs.append(f"[trend {name}] angle '{c.get('label')}' explanation too short (25+ words)")
    return errs


def main():
    with open(ARCHIVE, encoding="utf-8") as f:
        archive = json.load(f)
    if sys.argv[1] == "--backfill":
        with open(sys.argv[2], encoding="utf-8") as f:
            patch = json.load(f)
        by_id = {x["id"]: x for x in archive["articles"] + archive["trends"]}
        arts, trs = [], []
        for pid, upd in patch.items():
            if pid not in by_id:
                print(f"unknown id {pid}")
                sys.exit(1)
            merged = {**by_id[pid], **upd}
            (arts if pid.startswith("a") else trs).append(merged)
        errs = check(arts, trs, archive, skip_ids=set(patch))
    else:
        with open(sys.argv[1], encoding="utf-8") as f:
            data = json.load(f)
        new = data.get("articles", []) + data.get("trends", [])
        errs = content_errors(new, archive) + check(data.get("articles", []), data.get("trends", []), archive)
    if errs:
        print(f"❌ {len(errs)} problem(s):")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    print("✅ All checks passed")


if __name__ == "__main__":
    main()
