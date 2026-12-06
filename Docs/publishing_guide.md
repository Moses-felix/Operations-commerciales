# Publishing for free: dashboard, documents, video and portfolio

*Version française : [guide_publication.md](guide_publication.md)*

| What | Where (free) | Why |
|---|---|---|
| Interactive dashboard | **Tableau Public** | the only free host for Tableau workbooks, viewable without an account |
| Code, notebook, data, docs | **GitHub** (public repository) | shows your method; data recruiters look there |
| Demo video | **YouTube** as "unlisted" (or Vimeo) | mobile-friendly streaming, without using your site's bandwidth |
| PDF documentation | your site (`docs/` folder) or GitHub | light, downloadable files |
| Portfolio | **Netlify** (your current site) | ties everything together |

## 1. Tableau Public
1. Open the workbook in **Tableau Desktop Public Edition** (the Free Edition cannot publish).
2. *Server > Tableau Public > Save to Tableau Public*, with the title "Opérations commerciales GTM (FR)".
3. On the published page, open **Settings**: add the description (`Portfolio/project_description_EN.md`, or `Portfolio/description_projet.md` in French) and allow downloads if you wish.
4. Click **Share** and copy the link. It is used for the "View the dashboard" button and the embed code.

To update the online version, repeat step 2: publishing replaces the previous version.

## 2. GitHub
1. Create a public repository `operations-commerciales-tableau`.
2. Push the project folder. The `.gitignore` excludes the log, backups and the Google key.
3. GitHub rejects files over 100 MB. The `.twbx` (≈ 4 MB) and the Excel file go through without trouble. For a heavier file (video, old .pbix), use a **Release**: *Releases > Draft a new release* tab, then drag the file in as an attachment.
4. GitHub displays `README.md` (English) as the repository home page. It links to `LISEZMOI.md` (French), and vice versa.

## 3. Video
- Record 60 to 90 seconds: the business problem, one page, one filter, one insight. On Windows, use Win + Alt + R (Xbox Game Bar) or the Snipping Tool.
- Upload it to YouTube as **unlisted**, then embed it:
  ```html
  <iframe src="https://www.youtube-nocookie.com/embed/VIDEO_ID" title="Sales operations demo"
          loading="lazy" allowfullscreen style="width:100%;aspect-ratio:16/9;border:0"></iframe>
  ```
- Avoid hosting an MP4 directly on Netlify: on the free plan, each GB served to visitors uses credits, and the site is paused when they run out.
- For a silent preview on the project card, a short GIF or WebM (< 3 MB) is enough.

## 4. Netlify portfolio
1. Add the card and, if you like, the embedded dashboard: `Portfolio/integration_portfolio.html`.
2. Copy the PDFs (`Documentation_Operations_commerciales_FR.pdf` and `…_EN.pdf`) to your site's `docs/` folder, and the screenshots to `images/`.
3. Keep images light (WebP, ≤ 300 KB) and group your changes into a single deploy: on the current free plan, each production deploy also uses credits.

## 5. Option: fully automatic online refresh (Google Sheets)
Tableau Public re-reads only one kind of source without republishing: Google Sheets, once a day.
1. Create an empty Google Sheet. In Google Cloud, create a **service account**, enable the Google Sheets API and download the JSON key. Never publish it: it is excluded by `.gitignore`.
2. Share the Google Sheet with the service account's email, with Editor rights.
3. In the notebook, fill in `GOOGLE_SHEET_ID` and `CLE_COMPTE_SERVICE`, then run it once.
4. In Tableau:
   - create a Google Drive source pointing to that sheet, with the same relationships: Pipeline ↔ Activities on `Opportunity_ID`, Pipeline ↔ Appraisal on `Sales_Rep`;
   - use *Data > Replace Data Source* for each of the two sources (Pipeline and Funnel);
   - publish with **"Keep my data in sync"** ticked.
5. So that the data moves forward without your PC, `Automatisation/actualisation_quotidienne.yml` runs the notebook every day on GitHub Actions.
