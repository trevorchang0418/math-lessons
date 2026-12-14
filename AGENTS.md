# AGENTS.md — math-lessons


## Facts about this repo

- What it is: a static site of Taiwanese junior-high and senior-high math lecture notes (國一–高三, plus university calculus in `college_calculus/`), written in Traditional Chinese, served by GitHub Pages at https://trevorchang0418.github.io/math-lessons/ . No build step, no server code, no user input, no secrets.
- Layout: `index.html` (site home) · `assets/units.json` (the lesson catalogue: for each grade folder, its display name and the ordered list of lesson titles; lesson N is the N-th title) · `assets/style.css` (all styling) · `assets/lesson.js` (KaTeX auto-render with `$...$` inline and `$$...$$` display, `throwOnError: false`; expands every `<details>` while printing) · six grade folders `junior_grade1..3`, `senior_grade1..3` and `college_calculus/`, each with an `index.html` and `lesson_<N>_<title>.html`.
- Single source of truth: `assets/units.json` decides lesson numbers and titles. In-text references such as 「第 N 課〈title〉」 and every grade `index.html` are hand-written and must agree with it. When a lesson is inserted, every later 「第 N 課」 in that grade (and cross-grade references to it) shifts.
- Math rendering: KaTeX 0.16.11 from the jsdelivr CDN. Commands KaTeX does not define (e.g. `\cline`, `\parallelogram`) render as red source text, not as an error box. A bare `<` followed by a letter inside `$...$` is parsed as an HTML tag by the browser and swallows the text after it; write `\lt` or put a space after `<`.
- Lesson page structure: boxes `div.box` with a kind class: `def` 定義, `thm` 定理, `ex` 例題, `why` 為什麼, `tip`, `warn`, `ext` 延伸, `goal` 學習目標; worked solutions sit in `<details>`; `.practice` and `.answer-space` are exercises.
- Placeholder pages marked 「撰寫中」 exist; they are not finished lessons.
- Target reader: students in Taiwan under the 108 curriculum; `college_calculus/` is for university freshmen (rigorous proofs expected, curriculum claims do not apply). Statements such as 「舊課綱」「超出 108 課綱」「數甲才有」 are claims about the curriculum and need a source.

## What counts as an error here

1. A wrong mathematical statement, a missing condition, or an answer that does not match its problem.
2. A 「第 N 課」 reference that disagrees with `assets/units.json`.
3. Any KaTeX failure (red text or `.katex-error`) or `$...$` left unrendered.
4. Horizontal page scroll at 390 px viewport width (a phone). Wide formulas and tables should scroll inside their own box instead.
5. A historical, exam or curriculum claim with no source. Report it as "unsourced", not as wrong.

## Checks you can run (no install of anything into the repo)

| check | command | passes when |
|---|---|---|
| lesson-number references | `python3 -I -X utf8 tools/xref_lint.py .` | last line `problems=0` (UNKNOWN lines are paraphrases to read by hand; a dual reference such as 「國中二年級／高一第 7 課」 is a known false WRONG_CROSS) |
| layout + KaTeX at 390 / 1280 px | `python3 -X utf8 tools/layout_sweep.py https://trevorchang0418.github.io/math-lessons/ assets/units.json sweep.tsv` (needs `pip install playwright` and `playwright install chromium`) | no page with overflow at 390 px, KaTeX error count 0 on every page |

## How to report a finding

One finding per item: file:line · what is wrong · why (the correct statement or the rule above it breaks) · evidence tag: EXECUTED (you ran a check or recomputed it; paste the output), READ (you cite file:line only), INFERRED (reasoning only). Do not edit lesson files unless the owner asked for edits.

## Reading order for a reviewing agent

1. This file. 2. `assets/units.json`. 3. One grade at a time, lessons in order; a whole grade fits one pass, all 74 lessons do not, so split by grade. 4. Run the two checks above before reading for math.
