# HKDSE Daily: project instructions

A bilingual news site (https://buddygogo.github.io/hkdse-daily/) that helps Hong Kong secondary students prepare for
HKDSE English Language. Everything in this repository is public.

## Content rules come first

**Read `routine/content_rules.md` before adding or editing any story.** In short:
- no political news of any kind
- nothing unsuitable for a school (swearing, violence, sexual content, self-harm, gambling, gossip)
- only stories a student could use as an example in DSE writing or speaking (tourism, concerts that draw visitors, housing, cost of
  living, health, parenting all count); no celebrity gossip, stock-market or company news
- every new story is judged by a separate checker agent, which writes `review.json`; only scores of 4 or 5 are published
- `generate.py --merge` refuses anything the checker has not passed. Do not bypass it.

Stories taken down are remembered as fingerprints under `removed` in `archive.json`, and the gate stops them coming back.

## How it works

- `routine/daily.md`: what the scheduled task does every day (find, write, check, publish)
- `archive.json`: every article and trend; `index.html` and `a/` are generated from it, so never edit those by hand
- `python3 generate.py --build` rebuilds the site; `python3 check_data.py data.json` runs the quality gate
- `make_carousel.py`: turns chosen stories into 7-slide Instagram carousels with Gemini cover prompts
- `idea_bank.py`: brings the Buddy Gogo carousels onto the site (its page arrives with the new design)
- `routine/carousels.md`: how both run every day
- `.github/workflows/`: makes AI covers when `archive.json` changes on `main`. Never use news-site photos.

## Exam dates

2027 (HKEAA timetable, revised): Papers 1 and 2 on Friday 9 April, Paper 3 on Saturday 10 April, Speaking 9 to 18 March.
They live in `KNOWN_EXAM_DATES` in `generate.py`. Add 2028 when HKEAA publishes it (usually May), from the HKEAA PDF only.
Never estimate a date.

## Topics (category codes)

| Code | Shown as | | Code | Shown as |
|---|---|---|---|---|
| school | School Life | | hk | HK Culture |
| tech | Technology | | econ | Money & Shopping |
| health | Health | | law | Safety & Scams |
| social | Social Trends | | family | Family |
| pop | Pop Culture | | arts | Arts & Media |
| global | Travel & Tourism | | urban | City Living |
| career | Career | | env | Environment |
| sports | Sports | | | |

