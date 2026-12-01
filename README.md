# IE 421 - Data Science for Engineers Term Project (Please keep this main title in Readme as it is)

## The Shrinking Ice: is the Arctic losing its summer?
Arctic sea ice grows every winter and melts every summer, and satellites have measured this cycle daily since 1978. We asked how the cycle itself is changing and how closely the summer loss follows temperature and carbon dioxide. We combined three public datasets: daily sea-ice extent from the NSIDC Sea Ice Index, monthly Northern Hemisphere temperature anomalies from NASA GISTEMP, and monthly CO2 from NOAA's Mauna Loa observatory, joined by year and month for 1979–2025. Using the 1980s September average as a yardstick, we counted the days each year spent below it, tested when that count began to rise, compared each month across decades, related spring temperature to September ice after removing their shared trend, and compared the September loss per 10 ppm of CO2 before and after 2000. The ice now spends about three months a year below its old summer low, and the count has climbed steadily since the record began. Summer months lose ice far faster than winter months. A warm spring nudges September ice down only slightly, while the loss per 10 ppm of CO2 has stayed steady at about 0.3 million km². We conclude that the Arctic summer is getting longer.

## Student Names
Ada Güner Nohut (122203012)
Canberk Doğruoğlu (122202090)
Tümer Kaan Mutlu (122203046)
Yağız Efe (122203062)

Site: https://bilgi-ie-421.github.io/ie421-2026-2027-1-termproject-make-no-mistake/

## Files (Explain each of them with a sentence)
- `data/`: Contains the datasets used: NSIDC daily Arctic sea-ice extent, NASA GISTEMP Northern Hemisphere and global temperature anomalies, and NOAA Mauna Loa monthly CO2. The full description is in the data card, `data/README.md`. Raw downloads stay in `data/raw/` and are not committed; `data/processed/` holds the cleaned tables and the result tables of each question.
- `scripts/`: Scripts for downloading, cleaning, analysing and plotting the data. `download_data.py` downloads the raw files into `data/raw/`; `preprocess.py` cleans them and writes the daily, monthly and yearly tables to `data/processed/`; `eda.ipynb` is the exploratory analysis (first contact, one variable at a time, relationships, findings); `q1_days_below.py` counts the days per year below the 1980s September average (question 1); `q1_method_check.py` tests how question 1 fills the missing early days; `q1_onset.py` tests when the climb started (straight line vs. flat-then-rise, with detection and threshold checks); `q2_spring_link.py` relates spring temperature to September ice after removing the shared trend in two ways, with permutation and t-tests (question 2); `q3_co2_rate.py` compares the September loss per 10 ppm of CO2 before and after 2000, with a bootstrap, 1995/2005 checks and a search for the best break year (question 3); `figures.py` makes every figure shown on the website.
- `visuals/`: Includes the generated figures. On the website: `fig0_hook_floes.png` shows September ice per decade as shrinking floes (floe area proportional to extent); `fig1_days_below.png` shows the days per year below the 1980s September average with the straight-line trend; `fig2_monthly_loss.png` compares each month's ice in the 1980s and the 2010s as box plots; `fig3_daily_distribution.png` shows the distribution of daily extent in 1980–1989 and 2016–2025; `fig4_spring_link.png` shows spring temperature against September ice (question 2); `fig5_co2_rate.png` shows September ice against CO2 with one line per period (question 3); `fig6_daily_cycles.html` is the interactive chart of every year's daily curve; `fig7_cycle_animation.gif` is the animation of the yearly cycle from 1979 to 2025; `fig8_why_1979.png` shows Northern Hemisphere temperature since 1880 and CO2 since 1959 with our 1979–2025 window marked, to explain why the analysis starts in 1979. Analysis figures: `q1_days_below.png` and `q1_onset.png` (question 1), `q2_spring_link.png` (question 2) and `q3_co2_rate.png` (question 3).
- `index.html` and `css/`: Main webpage for GitHub Pages hosting.
- `PROPOSAL.md`, `AI_USAGE.md`: Our proposal and our AI usage statement.
- `requirements.txt`: Python libraries our scripts need.
- `.github/`: The automatic repository check. Leave it as it is.

## How to run (from the repository root)
The commands below reproduce every result and figure, in this order.
```
pip install -r requirements.txt
python scripts/download_data.py
python scripts/preprocess.py
jupyter nbconvert --to notebook --execute --inplace scripts/eda.ipynb
python scripts/q1_days_below.py
python scripts/q1_method_check.py
python scripts/q1_onset.py
python scripts/q2_spring_link.py
python scripts/q3_co2_rate.py
python scripts/figures.py
```

## Key findings
1. Arctic sea ice now spends about three months a year below its 1980s September average (94 days a year in 2016–2025 against 17 in 1979–1988), and the count has grown by about 21 days per decade since the satellite record began, with no late starting point.
2. A Northern Hemisphere spring warmer than the year before tends to bring less September ice (r = −0.41, p = 0.004), but it explains only about a sixth of the year-to-year swings, and the link disappears when years are compared with their long-term trend (r = −0.19).
3. September ice has fallen by about 0.3 million km² (roughly the area of Italy) for every 10 ppm of CO2, at the same rate before and after 2000 (−0.27 and −0.29; slope change p = 0.88), with a drop in level of 0.67 million km² around 2000.

## Hosting
The project is hosted using GitHub Pages: https://bilgi-ie-421.github.io/ie421-2026-2027-1-termproject-make-no-mistake/
