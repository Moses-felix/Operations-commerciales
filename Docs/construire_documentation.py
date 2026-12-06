# -*- coding: utf-8 -*-
"""
Construit la documentation PDF en français et en anglais :
    Docs/Documentation_Operations_commerciales_FR.pdf
    Docs/Documentation_Operations_commerciales_EN.pdf

Les captures d'écran sont lues dans le dossier Ecrans du projet :
    00_couverture.png (facultatif), 01_sante_du_pipeline.png, 02_commerciaux.png, 03_documentation.png
Une capture absente est remplacée par un cadre « capture à ajouter ».
Relancez le script après avoir ajouté ou mis à jour vos captures :
    python Docs/construire_documentation.py           (FR + EN)
    python Docs/construire_documentation.py en        (une seule langue)
Nécessite : pip install reportlab pillow pandas openpyxl
"""
import datetime as dt
import os
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image as RLImage, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle)

ICI = Path(__file__).resolve().parent
PROJET = ICI.parent
ECRANS, IMAGES = PROJET / "Ecrans", PROJET / "Images"
AUTEUR = "Moise HOUNMENOU"
LANGUE = "fr"   # langue du PDF en cours de construction


def L(fr, en):
    """Texte dans la langue du PDF en cours."""
    return fr if LANGUE == "fr" else en


def date_txt(d):
    return f"{d:%d/%m/%Y}" if LANGUE == "fr" else f"{d:%B} {d.day}, {d.year}"


def nb_txt(x):
    return f"{x:,.0f}".replace(",", " " if LANGUE == "fr" else ",")
TMP = Path(tempfile.mkdtemp())

# ------------------------------------------------------------------ polices (Windows, puis Linux)
CANDIDATS = [("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf"),
             ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
             ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]
for reg, bold in CANDIDATS:
    if os.path.exists(reg) and os.path.exists(bold):
        pdfmetrics.registerFont(TTFont("Texte", reg)); pdfmetrics.registerFont(TTFont("Texte-Gras", bold))
        FONTE_PIL = bold
        break
else:
    sys.exit("Aucune police TrueType trouvée (Segoe UI, Arial ou DejaVu Sans).")

ENCRE, GRIS, BLEU = colors.HexColor("#1F1F24"), colors.HexColor("#6B6B76"), colors.HexColor("#1E63E9")
S = {
    "titre": ParagraphStyle("titre", fontName="Texte-Gras", fontSize=21, leading=26, textColor=ENCRE, spaceAfter=8),
    "h1": ParagraphStyle("h1", fontName="Texte-Gras", fontSize=14, leading=18, textColor=ENCRE, spaceBefore=10, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="Texte-Gras", fontSize=11.5, leading=15, textColor=ENCRE, spaceBefore=6, spaceAfter=3),
    "corps": ParagraphStyle("corps", fontName="Texte", fontSize=10, leading=14.5, textColor=ENCRE, spaceAfter=6),
    "legende": ParagraphStyle("legende", fontName="Texte", fontSize=7.5, leading=10, textColor=GRIS, alignment=TA_CENTER, spaceAfter=8),
    "petit": ParagraphStyle("petit", fontName="Texte", fontSize=8, leading=11, textColor=GRIS),
    "cell": ParagraphStyle("cell", fontName="Texte", fontSize=8.5, leading=11.5, textColor=ENCRE),
    "cellg": ParagraphStyle("cellg", fontName="Texte-Gras", fontSize=8.5, leading=11.5, textColor=ENCRE),
}
LARGEUR = A4[0] - 40 * mm


def degrade(l, h):
    """Fond dégradé violet clair -> bleu clair (comme la documentation Superstore)."""
    import numpy as np
    a, b = np.array([199, 181, 245]), np.array([168, 205, 250])
    t = (np.linspace(0, 1, l)[None, :] + np.linspace(0, 1, h)[:, None]) / 2
    return Image.fromarray((a + (b - a) * t[..., None]).astype("uint8"), "RGB")


def capture(nom, legende, titre_vide):
    """Capture posée sur un fond dégradé, ou cadre « à ajouter »."""
    l, h = 1600, 980
    fond = degrade(l, h)
    chemin = ECRANS / nom
    if chemin.exists():
        cap = Image.open(chemin).convert("RGB")
        cap.thumbnail((l - 140, h - 120))
        masque = Image.new("L", cap.size, 0)
        ImageDraw.Draw(masque).rounded_rectangle((0, 0, *cap.size), 18, fill=255)
        ombre = Image.new("RGBA", (cap.width + 30, cap.height + 30), (0, 0, 0, 0))
        ImageDraw.Draw(ombre).rounded_rectangle((15, 20, cap.width + 15, cap.height + 25), 22, fill=(40, 30, 90, 70))
        x, y = (l - cap.width) // 2, (h - cap.height) // 2
        fond.paste(ombre, (x - 15, y - 15), ombre)
        fond.paste(cap, (x, y), masque)
    else:
        d = ImageDraw.Draw(fond)
        d.rounded_rectangle((90, 70, l - 90, h - 70), 26, fill=(255, 255, 255), outline=(150, 140, 210), width=4)
        f1, f2 = ImageFont.truetype(FONTE_PIL, 46), ImageFont.truetype(FONTE_PIL, 30)
        d.text((l // 2, h // 2 - 40), titre_vide, font=f1, fill=(60, 60, 80), anchor="mm")
        d.text((l // 2, h // 2 + 30), L("Capture à ajouter : ", "Screenshot to add: ") + f"Ecrans/{nom}", font=f2, fill=(120, 120, 140), anchor="mm")
        d.text((l // 2, h // 2 + 75), L("puis relancez Docs/construire_documentation.py", "then run Docs/construire_documentation.py again"), font=f2, fill=(120, 120, 140), anchor="mm")
    p = TMP / f"cadre_{LANGUE}_{nom}"
    fond.save(p)
    return [RLImage(str(p), width=LARGEUR, height=LARGEUR * h / l), Paragraph(legende, S["legende"])]


def auteur():
    photo = IMAGES / "photo_auteur.png"
    cell_photo = RLImage(str(photo), width=11 * mm, height=11 * mm * 512 / 470) if photo.exists() else ""
    texte = Paragraph(f"<font name='Texte-Gras'>{AUTEUR}</font><br/><font color='#6B6B76' size='8'>{L("Data Analyst Business Intelligence", "Business Intelligence Data Analyst")}</font>", S["corps"])
    t = Table([[cell_photo, texte]], colWidths=[14 * mm, LARGEUR - 14 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def tableau(lignes, largeurs):
    data = [[Paragraph(c, S["cellg"] if i == 0 else S["cell"]) for c in l] for i, l in enumerate(lignes)]
    t = Table(data, colWidths=[LARGEUR * w for w in largeurs], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ECEAF6")),
                           ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#D9D6E8")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t


def chiffres():
    """Quelques chiffres lus dans le classeur Excel (s'il existe)."""
    try:
        import pandas as pd
        p = pd.read_excel(PROJET / "Data Source" / "Pipeline_commercial.xlsx", sheet_name="Sales Pipeline Executive Final")
        a = pd.read_excel(PROJET / "Data Source" / "Pipeline_commercial.xlsx", sheet_name="Activities", usecols=["Activity_ID"])
        return len(p), len(a), pd.to_datetime(p.Created_Date).max()
    except Exception:
        return None


def separateur():
    t = Table([[""]], colWidths=[LARGEUR], rowHeights=[2])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, colors.HexColor("#D9D6E8"))]))
    return t


def pied(c, doc):
    c.saveState(); c.setFont("Texte", 7.5); c.setFillColor(GRIS)
    c.drawString(20 * mm, 12 * mm, L("Opérations commerciales GTM · Tableau · documentation",
                                     "GTM sales operations · Tableau · documentation"))
    c.drawRightString(A4[0] - 20 * mm, 12 * mm, f"{doc.page}")
    c.restoreState()


def construire(ch):
    sortie = ICI / f"Documentation_Operations_commerciales_{LANGUE.upper()}.pdf"
    st = []
    st += capture("00_couverture.png", L("Réalisé avec Tableau", "Built with Tableau"),
                  L("Opérations commerciales GTM", "GTM sales operations"))
    st.append(Paragraph(L("Opérations commerciales GTM : piloter le pipeline et la performance des commerciaux avec Tableau",
                          "GTM sales operations: managing the pipeline and sales rep performance with Tableau"), S["titre"]))
    st += [auteur(), Paragraph(date_txt(dt.date.today()), S["petit"]), Spacer(1, 6)]
    st.append(Paragraph(L(
        "Bienvenue dans le tableau de bord des opérations commerciales. Conçu dans Tableau, il suit la santé du "
        "pipeline, la conversion des opportunités et l'activité de dix commerciaux, toujours comparées à la même "
        "période de l'année précédente. Les données sont simulées en Python avec des règles de cohérence vérifiées "
        "à chaque mise à jour, et actualisées chaque jour par une tâche planifiée.",
        "Welcome to the sales operations dashboard. Built in Tableau, it tracks pipeline health, opportunity "
        "conversion and the activity of ten sales reps, always compared with the same period of the previous year. "
        "The data is simulated in Python with consistency rules checked on every refresh, and updated daily by a "
        "scheduled task. The dashboard itself is in French; this document explains it in English."), S["corps"]))
    if ch:
        st.append(Paragraph(L(
            f"Données au {date_txt(ch[2])} : {nb_txt(ch[0])} opportunités et {nb_txt(ch[1])} activités commerciales.",
            f"Data as of {date_txt(ch[2])}: {nb_txt(ch[0])} opportunities and {nb_txt(ch[1])} sales activities."),
            S["petit"]))
    st += [separateur(), Paragraph(L("Naviguer dans le tableau de bord", "Navigating the dashboard"), S["h1"]), Paragraph(L(
        "Le classeur compte trois tableaux de bord, accessibles par les onglets du haut et la barre d'icônes à gauche : "
        "<b>Santé du pipeline</b>, <b>Commerciaux</b> et <b>Documentation</b>. Le bouton « Détailler les KPI par "
        "segment ? » ouvre un sélecteur (secteur, gamme de produits, campagne, région, commercial, catégorie de compte) "
        "qui décompose chaque indicateur.",
        "The workbook has three dashboards, reachable from the tabs at the top and the icon bar on the left: "
        "<b>Santé du pipeline</b> (pipeline health), <b>Commerciaux</b> (sales reps) and <b>Documentation</b>. The "
        "button \"Détailler les KPI par segment ?\" (break KPIs down by segment) opens a selector (industry, product "
        "line, campaign, region, sales rep, account tier) that splits every KPI."), S["corps"])]

    st += [PageBreak(), Paragraph(L("Santé du pipeline", "Pipeline health (<i>Santé du pipeline</i>)"), S["h1"])]
    st += capture("01_sante_du_pipeline.png", L("Tableau de bord Santé du pipeline", "Pipeline health dashboard"),
                  L("Santé du pipeline", "Pipeline health"))
    st.append(Paragraph(L(
        "Cette page répond à trois questions : le pipeline suffit-il pour atteindre le quota, où les affaires "
        "ralentissent-elles et pourquoi les perd-on ? Six indicateurs ouvrent la page, chacun avec sa variation par "
        "rapport à N-1 et sa tendance mensuelle : opportunités créées, valeur attendue, cycle de vente moyen, taux de "
        "réussite, valeur des affaires gagnées et meilleur score d'activité.",
        "This page answers three questions: is the pipeline enough to hit quota, where do deals slow down, and why are "
        "they lost? Six KPIs open the page, each with its change versus the previous year (<i>N-1</i>) and its monthly "
        "trend: opportunities created, expected value, average sales cycle, win rate, won deal value and top activity "
        "score."), S["corps"]))
    st.append(Paragraph(L(
        "En dessous, la <b>couverture du pipeline</b> compare les affaires en cours au quota restant (objectif 3×), la "
        "<b>répartition des probabilités</b> montre le niveau de risque, le <b>nombre moyen de jours par étape</b> "
        "situe les goulets d'étranglement et les <b>motifs de perte</b> expliquent les échecs. À droite, "
        "l'<b>entonnoir</b> suit le nombre d'affaires qui atteignent chaque étape et la part perdue d'une étape à "
        "l'autre, avec la répartition des montants.",
        "Below, <b>pipeline coverage</b> compares open deals with the remaining quota (target 3×), the <b>probability "
        "distribution</b> shows the level of risk, <b>average days per stage</b> locates bottlenecks and <b>loss "
        "reasons</b> explain failures. On the right, the <b>funnel</b> tracks how many deals reach each stage and the "
        "share lost from one stage to the next, with the breakdown of amounts."), S["corps"]))

    st += [PageBreak(), Paragraph(L("Commerciaux", "Sales reps (<i>Commerciaux</i>)"), S["h1"])]
    st += capture("02_commerciaux.png", L("Tableau de bord Commerciaux", "Sales reps dashboard"),
                  L("Commerciaux", "Sales reps"))
    st.append(Paragraph(L(
        "La page Commerciaux classe les dix commerciaux par score d'activité et met en regard les meilleurs et les "
        "moins performants, en nombre d'affaires gagnées et en taux de réussite. Choisissez un commercial pour suivre "
        "ses montants gagnés face à sa contribution au quota, l'évolution de ses affaires et de ses activités, et son "
        "évaluation (note, ancienneté, commentaire). Cliquez sur un nom pour l'ajouter à l'évaluation ou l'en retirer.",
        "The sales reps page ranks the ten reps by activity score and sets the top and bottom performers side by side, "
        "by deals won and by win rate. Pick a rep to follow their won amounts against their quota contribution, the "
        "trend of their deals and activities, and their appraisal (rating, tenure, comment). Click a name to add it to "
        "or remove it from the appraisal."), S["corps"]))

    st += [PageBreak(), Paragraph(L("Documentation intégrée", "Built-in documentation"), S["h1"])]
    st += capture("03_documentation.png", L("Tableau de bord Documentation", "Documentation dashboard"), "Documentation")
    st.append(Paragraph(L(
        "La troisième page rappelle l'objectif du tableau de bord, son public, la provenance des données, les "
        "inspirations et la liste des corrections apportées au design d'origine.",
        "The third page states the dashboard's purpose, its audience, where the data comes from, its inspirations and "
        "the list of fixes made to the original design."), S["corps"]))

    st += [PageBreak(), Paragraph(L("Définitions des indicateurs", "KPI definitions"), S["h1"]), tableau(L([
        ["Indicateur", "Définition", "Comparaison"],
        ["Opportunités créées", "Montant des opportunités créées depuis le 1er janvier", "Même période N-1"],
        ["Valeur attendue", "Σ montant × probabilité de gain (100 % gagnée, 0 % perdue, probabilité de l'étape sinon)", "Même période N-1"],
        ["Taux de réussite", "Affaires gagnées / (gagnées + perdues) ; les affaires en cours sont exclues", "Même période N-1"],
        ["Cycle de vente moyen", "Moyenne de (date de clôture − date de création) des affaires clôturées", "Même période N-1"],
        ["Valeur gagnée", "Montant des affaires gagnées créées depuis le 1er janvier", "Même période N-1"],
        ["Couverture du pipeline", "Affaires en cours / (quota − montant gagné clôturé dans l'année) ; à risque si < 3", "Objectif 3×"],
        ["Meilleur score d'activité", "Plus forte somme de scores d'activité d'un commercial (e-mail 5–10, appel 8–15, réunion 12–20, démo 18–25)", "Même période N-1"],
        ["Entonnoir", "Nombre d'affaires ayant atteint chaque étape ; perte = écart avec l'étape précédente", "—"],
    ], [
        ["KPI (French label)", "Definition", "Comparison"],
        ["Opportunities created (<i>Opportunités créées</i>)", "Amount of opportunities created since January 1", "Same period last year"],
        ["Expected value (<i>Valeur attendue</i>)", "Σ amount × win probability (100% won, 0% lost, stage probability otherwise)", "Same period last year"],
        ["Win rate (<i>Taux de réussite</i>)", "Deals won / (won + lost); open deals are excluded", "Same period last year"],
        ["Average sales cycle (<i>Cycle de vente moyen</i>)", "Average of (close date − creation date) for closed deals", "Same period last year"],
        ["Won value (<i>Valeur gagnée</i>)", "Amount of won deals created since January 1", "Same period last year"],
        ["Pipeline coverage (<i>Couverture du pipeline</i>)", "Open deals / (quota − won amount closed this year); at risk if < 3", "Target 3×"],
        ["Top activity score (<i>Meilleur score d'activité</i>)", "Highest total activity score of a rep (email 5–10, call 8–15, meeting 12–20, demo 18–25)", "Same period last year"],
        ["Funnel (<i>Entonnoir</i>)", "Number of deals that reached each stage; loss = gap with the previous stage", "—"],
    ]), [0.24, 0.56, 0.20])]

    st += [Paragraph(L("Données et mise à jour", "Data and refresh"), S["h1"]), Paragraph(L(
        "Le notebook <b>Code/Mise_a_jour_donnees_Pipeline.ipynb</b> produit le classeur <b>Data Source/"
        "Pipeline_commercial.xlsx</b> (4 feuilles). Le générateur est stable : toute la vie d'une opportunité est tirée "
        "à sa création, puis révélée jour après jour. Les affaires clôturées ne changent donc jamais d'une exécution à "
        "l'autre, les affaires en cours progressent et de nouvelles opportunités apparaissent. Quinze contrôles "
        "bloquent l'écriture en cas d'incohérence.",
        "The notebook <b>Code/Mise_a_jour_donnees_Pipeline.ipynb</b> produces the workbook <b>Data Source/"
        "Pipeline_commercial.xlsx</b> (4 sheets). The generator is stable: an opportunity's whole life is drawn when it "
        "is created, then revealed day by day. Closed deals therefore never change between runs, open deals progress "
        "and new opportunities appear. Fifteen checks block the write if anything is inconsistent."), S["corps"]),
        tableau(L([
        ["Étape", "Outil", "Rôle"],
        ["1. Planification", "Planificateur de tâches Windows", "lance <b>cron_pipeline.bat</b> chaque jour à 00:15"],
        ["2. Données", "run_notebook.py + notebook", "génère, contrôle, sauvegarde l'ancien fichier, écrit Excel et CSV"],
        ["3. Classeur", "actualiser_twbx.py (Hyper API)", "met à jour les extraits dans le .twbx, sans ouvrir Tableau"],
        ["4. Copie", "robocopy", "copie Data Source dans OneDrive\\Fichier_Tableau\\&lt;projet&gt;"],
        ["5. Publication", "Tableau Desktop Public Edition", "Serveur > Tableau Public > Enregistrer"],
    ], [
        ["Step", "Tool", "Role"],
        ["1. Scheduling", "Windows Task Scheduler", "runs <b>cron_pipeline.bat</b> every day at 00:15"],
        ["2. Data", "run_notebook.py + notebook", "generates, checks, backs up the old file, writes Excel and CSV"],
        ["3. Workbook", "actualiser_twbx.py (Hyper API)", "updates the extracts inside the .twbx, without opening Tableau"],
        ["4. Copy", "robocopy", "copies Data Source to OneDrive\\Fichier_Tableau\\&lt;project&gt;"],
        ["5. Publishing", "Tableau Desktop Public Edition", "Server > Tableau Public > Save"],
    ]), [0.2, 0.32, 0.48])]

    st += [PageBreak(), Paragraph(L("Corrections apportées au design d'origine", "Fixes to the original design"), S["h1"]),
           Paragraph(L(
        "Le design s'inspire du Viz of the Day <i>Sales Operation Dashboard</i> de Michael Fajemilehin. Le classeur a été "
        "traduit en français et plusieurs indicateurs ont été corrigés : taux de réussite calculé sans les affaires en "
        "cours, cycle de vente mesuré de la création à la clôture, valeur attendue fondée sur la probabilité de gain, "
        "couverture rapportée au quota restant, entonnoir cumulatif (une ligne par étape atteinte) et date « Cumul "
        "annuel au … » calculée automatiquement. Les données d'origine, incohérentes (étape et statut contradictoires, "
        "dates de clôture antérieures à la création, trois devises additionnées), ont été remplacées. La feuille de "
        "brouillon « Table », restée visible en onglet, a été supprimée.",
        "The design is inspired by Michael Fajemilehin's Viz of the Day <i>Sales Operation Dashboard</i>. The workbook "
        "was translated into French and several KPIs were fixed: win rate computed without open deals, sales cycle "
        "measured from creation to close, expected value based on win probability, coverage relative to the remaining "
        "quota, cumulative funnel (one row per stage reached) and an automatically computed \"year to date as of …\" "
        "label. The original data, which was inconsistent (contradictory stage and status, close dates before creation, "
        "three currencies added together), was replaced. The leftover draft sheet \"Table\", still visible as a tab, was "
        "deleted."), S["corps"]),
        KeepTogether([Paragraph(L("Limite connue", "Known limitation"), S["h2"]), Paragraph(L(
        "Les KPI « YTD » filtrent les opportunités sur leur date de création : les affaires récentes n'ont pas encore eu "
        "le temps de se clôturer, ce qui tire le taux de réussite et la valeur gagnée vers le bas face à N-1.",
        "The YTD KPIs filter opportunities on their creation date: recent deals have not had time to close yet, which "
        "pulls the win rate and won value down compared with the previous year."), S["corps"])])]

    doc = SimpleDocTemplate(str(sortie), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm,
                            bottomMargin=20 * mm, author=AUTEUR,
                            title=L("Opérations commerciales GTM — Documentation", "GTM Sales Operations — Documentation"))
    doc.build(st, onFirstPage=pied, onLaterPages=pied)
    print(f"PDF écrit : {sortie}")


if __name__ == "__main__":
    langues = [a.lower() for a in sys.argv[1:]] or ["fr", "en"]
    if not set(langues) <= {"fr", "en"}:
        sys.exit("Langues possibles : fr, en")
    donnees = chiffres()
    for LANGUE in langues:
        construire(donnees)
