# AI usage statement

List every use of an AI assistant (ChatGPT, Claude, Copilot, Gemini, etc.) in this project. Every member must be able to explain all submitted code and figures.

| Date | Tool | Task (what you asked) | Where it is used (file/section) | What you verified and how |
|---|---|---|---|---|
| 2026-11-17 | Claude Code (Claude Opus 5.5) | Code for downloading and cleaning the three datasets, following the cleaning decisions in our data card | `scripts/download_data.py`, `scripts/preprocess.py` | Ran both scripts; checked September 2012 extent (3.57) and the 2012 spring anomaly (0.90) against the values the sources publish. |
| 2026-11-17 | Claude Code (Claude Opus 5.5) | Code for the EDA notebook sections we planned | `scripts/eda.ipynb` | Ran it top to bottom; the findings section was rewritten by the team. |
| 2026-11-17 – 12-03 | Claude Code (Claude Opus 5.5) | Code for our three questions with the methods we chose; later simplified at our request to methods covered in class | `scripts/q1_days_below.py`, `q1_method_check.py`, `q2_spring_link.py`, `q3_co2_rate.py` | Checked the threshold (7.207) by hand, fitted each period separately to check the slopes, and tested the gap-filling method on complete years. |
| 2026-11-19 – 12-06 | Claude Code (Claude Opus 5.5) | Brainstorm of chart types, then plotting code for the figures we chose | `scripts/figures.py`, `visuals/` | Checked every number in titles and labels against the result tables, and checked the course figure rules. |
| 2026-12-06 – 12-08 | Claude Code (Claude Opus 5.5) | Code for the interactive "You Draw It" chart and its accuracy score; later rebuilt to our design: the reader clicks a guess every second year, skipped years are joined by a straight line, and accuracy comes from the average gap at the 13 guess years | `visuals/fig_you_draw_it.html`, `scripts/figures.py` | We tried it ourselves; one accuracy was recomputed separately and matched; tested at desktop and phone width. |
| 2026-11-30 – 12-06 | Claude Code (Claude Opus 5.5) | Draft of the website text and layout from our story outline and conclusions, revised over several rounds of our feedback | `index.html`, `css/style.css` | Checked every number against the result tables and opened every reference link. |
| 2026-11-30 – 12-06 | Claude Code (Claude Opus 5.5) | Draft of the README abstract and key findings from our results | `README.md` | Checked the numbers; abstract is 192 words. |
| 2026-12-07 – 12-08 | Claude Code (Claude Opus 5.5 and Claude Sonnet) | Code for our redesign of the website as one scrolling story, then the changes we asked for after reviewing it (our longer text back in, box plot instead of the month wheel, our chosen theme, moved to the main page, a new icon for the months stop) | `index.html`, `css/`, `js/`, `art/`, `visuals/`, `scripts/story_figures.py`, `scripts/story_visuals.py` | Checked every number against our result tables and the course figure rules; checked the page on desktop and phone. |

Sections written entirely in our own words: data card, limitations, conclusions.

Generated text declaration: Claude Code drafted the rest of the website text and the README abstract and key findings from our outline and results; we revised them over several rounds of feedback and checked every number. The text of the redesigned site comes from our earlier website text, edited by us.
