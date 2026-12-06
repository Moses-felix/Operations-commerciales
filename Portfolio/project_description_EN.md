# GTM sales operations — Tableau

*Version française : [description_projet.md](description_projet.md)*

## Short text (portfolio card)
Pipeline, conversion and activity of 10 sales reps. Fixed KPIs, consistent Python data refreshed daily by a scheduled task.

## Long text (project page, Tableau Public, GitHub)
**Context.** A sales leadership team wants to know whether its pipeline is enough to hit quota, where deals slow down and which reps need support.

**What I did.**
- **Adapted** a reference Tableau dashboard into French (original design: Michael Fajemilehin, Viz of the Day).
- **Audited and fixed 7 KPIs**:
  - win rate computed without open deals;
  - sales cycle measured from creation to close;
  - expected value = amount × probability;
  - coverage computed on the remaining quota;
  - cumulative funnel;
  - average days per stage;
  - unbiased year-over-year comparisons.
- **Data simulated in Python**: 2,300 opportunities, 14,000 activities, 10 sales reps. The generator is *stable*: the past never changes, and open deals move forward every day. 15 consistency checks block the write if anything is wrong.
- **Automation**: a Windows scheduled task runs the notebook, updates the `.twbx` extracts with the Hyper API, then copies the data to OneDrive. Everything is logged, with 7 backups kept.
- **Documentation** in French and English (PDF and Markdown).

**Results (data as of 12/04/2026).** Quota 78% achieved, pipeline coverage of 3.6×, sales cycle shortened from 87 to 63 days, and +12% opportunities created compared with last year.

**Tools.** Tableau Desktop Public Edition, Python (pandas, numpy, Tableau Hyper API, ReportLab), Excel, Windows Task Scheduler, OneDrive.

## Interview questions to prepare
1. Why must the win rate exclude open deals?
2. Why did comparing an "open pipeline" with last year give +1,300%?
3. How does the generator guarantee the past does not change from one day to the next?
4. What limitation remains? The YTD KPIs filter on creation date: how would you fix that?
