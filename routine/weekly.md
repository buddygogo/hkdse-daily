# Weekly Idea Tank: adding a week to the site

A separate Sunday task makes the weekly set (an artifact page titled "DSE Idea Tank <D Mon YYYY>" and its PDF).
If any step fails, say so in the report and leave the site as it is.

1. Put the finished `index.html` and `DSE-Idea-Tank-YYYY-MM-DD.pdf` (the Monday) in one folder outside this repository.
2. A separate checker agent scores every story with `routine/content_rules.md`. Only 4 and 5 go on the site: replace or drop anything
   lower, fix what it lists, and make the PDF again. Name the department, not the official, and leave out any line marked
   "to be checked".
3. `python3 weekly_tank.py --add FOLDER YYYY-MM-DD`, then `python3 generate.py --build`.
   Where Google Fonts are blocked, set `WEEKLY_FONTS_CSS` to a local `@font-face` file so the cover picture uses the right letters.
4. Look at the section and the new page at 390, 820 and 1366 px. Nothing may scroll sideways.
5. Commit `weekly.json`, `weekly/`, `index.html` and `a/`, then `git pull --rebase` and push to `main`. If the rebase meets a conflict in a
   generated file, start again from `origin/main` and repeat step 3.

Never edit `weekly/<date>/index.html` by hand: change the source page and add the week again.
