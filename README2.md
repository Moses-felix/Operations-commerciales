# GTM sales operations — French-language Tableau project

*Version française : [README.md](README.md)*

**Live dashboard: [Tableau Public](https://public.tableau.com/views/Operations_commerciales_GTM/Santdupipeline)**

This project is a Tableau sales dashboard organised into three pages: *Santé du pipeline* (pipeline health), *Commerciaux* (sales reps) and *Documentation*. Its data is simulated in Python. The data is consistent, stable from one day to the next and refreshed daily by a scheduled task, which then copies it to OneDrive.

The dashboard itself is in French. The English PDF (`Docs/Documentation_Operations_commerciales_EN.pdf`) explains it and translates the labels.

> Original design: **Michael Fajemilehin** (*Sales Operation Dashboard*, Viz of the Day, Tableau Public).
> Adaptation, French translation, KPI fixes, data and automation: **Moise Hounmenou**.

## 1. Getting started (5 minutes)

1. Copy the folder wherever you like, for example `D:\A_PROJET\Operations_commerciales_dashboard\`.
2. Install **Tableau Desktop Public Edition** (free). The *Free Edition* cannot publish to Tableau Public.
3. Double-click **`Operations_commerciales_GTM_FR.twbx`**. The data is already included.
4. If Tableau asks where the data is, or if you want to refresh from Excel: *Data* menu → for **each of the two sources** → *Edit Connection* → choose `Data Source\Pipeline_commercial.xlsx`.
   - "Pipeline commercial" source: sheets `Sales Pipeline Executive Final`, `Activities`, `Appraisal`.
   - "entonnoir" (funnel) source: sheets `Sales Pipeline Funnel`, `Activities`, `Appraisal`.

## 2. Contents

```
Operations_commerciales_dashboard/
├── Operations_commerciales_GTM_FR.twbx     ← workbook to open (data included)
├── README.md · README2.md                  ← French and English readme
├── Code/
│   ├── Mise_a_jour_donnees_Pipeline.ipynb  ← generation + checks + backup + write + summary
│   ├── generateur.py                       ← simulation rules and 15 consistency checks
│   ├── run_notebook.py                     ← runs the notebook without Jupyter (--set, --simulation)
│   ├── actualiser_twbx.py                  ← updates the extracts INSIDE the .twbx (without opening Tableau)
│   ├── cron_pipeline.bat                   ← daily task: notebook → .twbx → OneDrive copy
│   ├── installer_tache_planifiee.bat       ← creates the Windows task (every day at 00:15)
│   └── requirements.txt
├── Data Source/
│   ├── Pipeline_commercial.xlsx            ← 4 sheets read by Tableau
│   ├── csv/                                ← same tables as CSV
│   └── Sauvegardes/                        ← previous versions (7 kept, excluded from OneDrive)
├── Docs/
│   ├── Documentation_Operations_commerciales_FR.pdf · …_EN.pdf
│   ├── construire_documentation.py         ← rebuilds both PDFs with your screenshots
│   ├── dictionnaire_donnees.md · corrections_kpi.md · guide_publication.md   (FR)
│   └── data_dictionary.md · kpi_fixes.md · publishing_guide.md               (EN)
├── Ecrans/                                 ← your screenshots (see Ecrans/LISEZMOI.md)
├── Images/                                 ← author photo
├── Portfolio/                              ← project card, embed code, FR and EN texts
└── Automatisation/                         ← GitHub Actions + Google Sheets option
```

## 3. Automatic refresh (scheduled task)

1. Create the Python environment once. From a terminal in the `Code` folder:
   ```bat
   D:\A_PROJET\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
2. Open `Code\cron_pipeline.bat` and adjust the two lines in the **A ADAPTER** ("to adapt") section:
   - `PYTHON`: path to your venv (`D:\A_PROJET\.venv\Scripts\python.exe` by default);
   - `DOSSIER_ONEDRIVE`: OneDrive folder (`Fichier_Tableau` by default, next to your `Fichier_Power_BI`).
3. Dry run without writing anything: `cron_pipeline.bat --simulation`, then read `Code\log_pipeline.txt`.
4. Double-click **`installer_tache_planifiee.bat`**: the "Tableau - Pipeline commercial" task runs every day at 00:15.

Each run follows five steps:
1. The notebook adds the day's opportunities, moves open deals forward and checks data consistency.
2. It backs up the old Excel file, then writes the new one.
3. `actualiser_twbx.py` updates the data inside the `.twbx`. It skips this step if the workbook is open in Tableau.
4. `robocopy` copies `Data Source` to `%OneDrive%\Fichier_Tableau\Operations_commerciales_dashboard\Data Source`.
5. The result is written to `Code\log_pipeline.txt`. Return codes: 0 = OK, 1 = notebook, 2 = extracts, 3 = OneDrive.

**Good to know.** Tableau Public reads neither OneDrive nor your local files. After the refresh, open the `.twbx` and republish it (*Server > Tableau Public > Save*). For a fully automatic online refresh, use Google Sheets (see `Docs/publishing_guide.md` and `Automatisation/`).

## 4. Expected values (data as of 12/04/2026, quota €75M)

| KPI | YTD | Same period last year |
|---|---|---|
| Opportunities created | 1,180 (€226.5M) | 1,049 (€201.6M) |
| Expected value | €57.4M | €58.8M |
| Win rate | 22.8% | 31.1% |
| Average sales cycle | 63 days | 87 days |
| Quota attainment · coverage | 78% · 3.6× | — |

Amounts change every day with the refresh: only deals that are already closed stay the same.

## 5. Customising

- **Photo and credit**: `Images/photo_auteur.png` (same name in the .twbx: `Image` folder), "Adapté par" text in the header.
- **Quota**: "Quota commercial" parameter in Tableau and `QUOTA` in the notebook.
- **Volume or history**: `NB_OPPORTUNITES_PAR_AN`, `CROISSANCE`, `ANNEE_DEBUT`, `GRAINE` in the notebook. Changing the seed or the start year creates a different history.
- **PDF documentation**: put your screenshots in `Ecrans/`, then run `python Docs\construire_documentation.py`. The script builds the French and English PDFs.
