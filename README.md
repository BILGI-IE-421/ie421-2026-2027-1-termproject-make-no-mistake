# IE 421 - Data Science for Engineers Term Project 

## The Shrinking Ice: is the Arctic losing its summer?
Arctic sea ice grows every winter and melts every summer, and satellites have measured this cycle daily since 1978. We asked how the cycle itself is changing and how closely the summer loss follows temperature and carbon dioxide. We combined three public datasets: daily sea-ice extent from the NSIDC Sea Ice Index, monthly Northern Hemisphere temperature anomalies from NASA GISTEMP, and monthly CO2 from NOAA's Mauna Loa observatory, joined by year and month for 1979–2025. Using the 1980s September average as a yardstick, we counted the days each year spent below it, compared each month across decades, related the year-to-year change in spring temperature to the change in September ice, and compared the September loss per 10 ppm of CO2 before and after 2000. The ice now spends about three months a year below its old summer low, and the count has climbed steadily since the record began. Late summer loses ice far faster than winter. A warm spring nudges September ice down only slightly, while the loss per 10 ppm of CO2 has stayed steady at about 0.3 million km². We conclude that the Arctic is steadily losing its summer ice.

## Student Names
Ada Güner Nohut (122203012)
Canberk Doğruoğlu (122202090)
Tümer Kaan Mutlu (122203046)
Yağız Efe (122203062)

Site: https://bilgi-ie-421.github.io/ie421-2026-2027-1-termproject-make-no-mistake/

## Files 
- `data/`: Contains the datasets used: NSIDC daily Arctic sea-ice extent, NASA GISTEMP Northern Hemisphere and global temperature anomalies, and NOAA Mauna Loa monthly CO2. The full description is in the data card, `data/README.md`. Raw downloads stay in `data/raw/` and are not committed; `data/processed/` holds the cleaned tables and the result tables of each question.
- `scripts/`: Scripts for downloading, cleaning, analysing and plotting the data. `download_data.py` downloads the raw files into `data/raw/`; `preprocess.py` cleans them and writes the daily, monthly and yearly tables to `data/processed/`; `eda.ipynb` is the exploratory analysis (first contact, one variable at a time, relationships, findings); `q1_days_below.py` counts the days per year below the 1980s September average, averages them per decade and fits a straight-line trend with a 95% interval (question 1); `q1_method_check.py` tests how question 1 fills the missing early days; `q2_spring_link.py` relates the year-to-year change in spring temperature to the change in September ice, with a t-test and a check without 2007 and 2012 (question 2); `q3_co2_rate.py` compares the September loss per 10 ppm of CO2 before and after 2000 in one regression with t-tests, and repeats it for 1995 and 2005 (question 3); `figures.py` holds the drawing code of the six course figures; `story_figures.py` uses it to make the versions shown on the website, in the site's colours and font; `story_visuals.py` makes the small pictograms of the website and `numbers.json`, the numbers the page quotes.
- `visuals/`: Includes the generated figures. The six course figures on the website: `fig_you_draw_it.html` is the interactive plotly chart where the reader clicks a guess of September ice for every second year from 2001 to 2025, reveals the real line and gets an accuracy score from the gap at each guess; `fig_why_1979.png` shows Northern Hemisphere temperature since 1880 and CO2 since 1959 with our 1979–2025 window marked, to explain why the analysis starts in 1979 (trend over time); `fig_cycle_animation.gif` is the animation of the yearly ice cycle from 1979 to 2025 with a counter of days below the 1980s September average (advanced figure); `fig_daily_distribution.png` shows the distribution of daily extent in 1980–1989 and 2016–2025 (distribution); `fig_monthly_loss.png` compares each month's ice in the 1980s and 2016–2025 as box plots (comparison); `fig_relationships.png` shows spring temperature against September ice (question 2) and September ice against CO2 with one line per period (question 3) (relationship). Pictograms on the website: `ice_circles.svg`, `calendar_days.svg`, `decades_steps.svg` and `waffle_17.svg`, with `numbers.json`. Analysis figures made by the question scripts: `q1_days_below.png`, `q2_spring_link.png` and `q3_co2_rate.png`.
- `index.html`, `css/` and `js/`: Main webpage for GitHub Pages hosting: one scrolling story along a road, built as the reader scrolls. `art/` holds the illustrations of the page and their sources (`art/SOURCES.md`); `fonts/` holds the fonts with their open licences.
- `PROPOSAL.md`, `AI_USAGE.md`: Our proposal and our AI usage statement.
- `requirements.txt`: Python libraries our scripts need.
- `.github/`: The automatic repository check. Leave it as it is.

## How to run
The commands below reproduce every result and figure, in this order.
```
pip install -r requirements.txt
python scripts/download_data.py
python scripts/preprocess.py
jupyter nbconvert --to notebook --execute --inplace scripts/eda.ipynb
python scripts/q1_days_below.py
python scripts/q1_method_check.py
python scripts/q2_spring_link.py
python scripts/q3_co2_rate.py
python scripts/story_figures.py
python scripts/story_visuals.py
```

## Key findings
1. Arctic sea ice now spends about three months a year below its 1980s September average (94 days a year in 2020–2025 against 17 in the 1980s), and the count has grown by about 21 days per decade (95% interval 18–25) since the satellite record began.
2. A Northern Hemisphere spring warmer than the year before tends to bring less September ice (r = −0.41, p = 0.005), but it explains only 17% of the year-to-year swings, so it nudges single years rather than driving the long decline.
3. September ice has fallen by about 0.3 million km² (roughly the area of Italy) for every 10 ppm of CO2, at the same rate before and after 2000 (−0.27 and −0.29; slope change p = 0.88), with one drop in level of 0.67 million km² around 2000.

## Hosting
The project is hosted using GitHub Pages: https://bilgi-ie-421.github.io/ie421-2026-2027-1-termproject-make-no-mistake/
