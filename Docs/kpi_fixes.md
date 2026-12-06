# Fixes made to the original workbook

*Version française : [corrections_kpi.md](corrections_kpi.md)*

## KPIs

| KPI | Before | Problem | After |
|---|---|---|---|
| Win rate | won / all opportunities | open deals are counted, so the rate is underestimated | won / (won + lost) |
| Sales cycle | average `Days_in_Stage` of open deals | measures age in the current stage, not a cycle | average of close − creation, closed deals |
| Weighted pipeline → **Expected value** | `SUM(Quota_Contribution)` on open deals, compared with last year | deals created last year are almost all closed, hence swings of +800% | Σ amount × probability (100% won, 0% lost), all opportunities created |
| Total pipeline value → **Opportunities created** | open deals created during the year, compared with last year | same bias: +1,300% | amount of all opportunities created, compared with the same period last year |
| Pipeline coverage | YTD amount / quota, filtered on open deals | includes won and lost; the filter cancelled the calculation | open deals / (quota − won amount closed this year); at risk if < 3 (not ≤ 3) |
| Funnel | number of deals **currently** in each stage | the "Closed" column exceeded the others (+393%) | number of deals that **reached** each stage ("entonnoir" source) |
| Average days per stage | cycle length (empty for open stages) | ">4 null values" | days actually spent in each stage; Prospect → Negotiation order fixed |

## Display
- Translation of every text: titles, tooltips, documentation, field names, parameters and values, including the members of the stage group (Prospect… Clôturée).
- Titles shortened so they do not overflow: "Cycle de vente moyen", "Meilleur score d'activité". KPI subtitles in the form "en hausse de X vs N-1" (up X vs last year).
- "Cumul annuel au …" (year to date as of …): the date is computed from the latest creation date and shown in the title of a hidden sheet, so that it is not truncated.
- Wider "Adapté par :" credit. Quota line renamed "Quota commercial". Euro formats.
- Draft sheet "Table" deleted (December 2026). It was the only sheet not used in any dashboard, and it was still visible as a tab. The 71 other sheets are all used by the dashboards and stay hidden.

## Data
The original data, generated with ChatGPT, was inconsistent: contradictory stage and status, close dates before creation, three currencies added together.

It is replaced by a stable generator, `Code/generateur.py`, which applies 15 blocking checks before any write.

## Bilingual documentation (December 2026)
`Docs/construire_documentation.py` produces a French PDF and an English PDF. `README2.md`, `Docs/data_dictionary.md`, `Docs/kpi_fixes.md`, `Docs/publishing_guide.md` and `Portfolio/project_description_EN.md` are the English versions of the documents.

## Known limitation
The "YTD" KPIs filter on the creation date. Recent deals have not had time to close yet, which lowers the win rate and won value compared with last year.

To remove this bias, won deals would need to be filtered on their close date. It is a good question to prepare for an interview.
