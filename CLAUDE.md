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
- `idea_bank.py` + `idea_bank.json` + `ideas/`: the Idea Bank, brought in from the Buddy Gogo Instagram carousels
- `weekly_tank.py` + `weekly.json` + `weekly/<Monday>/`: the Weekly Idea Tank, a full page and PDF for each week in its own section
  (`#weekly`). Separate from the Idea Bank. Each week keeps its own poster cover and colours; how to add one is in `routine/weekly.md`
- `make_carousel.py`: turns chosen stories into 7-slide Instagram carousels with Gemini cover prompts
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

## Design rules (keep these when editing `generate.py`)

- **Covers:** an article without a photo shows its own `cover_text` headline in large type in one of the palette colours
  (`_tile()`). Never go back to gradients or emoji as pictures.
- **Every cover carries English as well as Chinese:** Idea Bank posts keep their own Instagram cover design
  (`ideas/<no>/cover.webp`, drawn by `idea_bank.py --covers`) with the English line or key phrase added; news covers
  show the story's first key phrase under the Chinese headline.
- **Yellow highlighter = a phrase worth learning.** Do not use it as decoration.
- **No sideways scrolling anywhere:** no carousels, rails, tickers or scrolling menus. Lists wrap or stack.
- **Idea Bank slides are stacked and scroll down**, one column at every width. Never turn them into a swipe carousel.
- **Icons** come from the SVG sprite in `HTML_TEMPLATE` (`_ico("sound")`), not emoji.
- **Fonts:** Gabarito (headlines, buttons), Atkinson Hyperlegible Next (reading text), Noto Sans HK (Chinese).
- Check phone (390px), tablet (820px) and laptop (1366px) widths before publishing.
- **Cover colours vary inside a topic** (`assign_cover_colours()`): neighbours never share a hue. The topic's own colour is
  only for its label and menu square.
- **Theme row:** laptops and tablets show two lines of themes under the logo (`build_theme_row()`, order in `_ROW_ORDER`), one
  line once the reader scrolls. Environment is left out of the row on purpose and sits under "More topics". Phones use the
  bottom bar.
