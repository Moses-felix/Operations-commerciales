# -*- coding: utf-8 -*-
"""
Générateur de données commerciales cohérentes et STABLES pour le tableau de bord Tableau
« Opérations commerciales GTM ».

Stable = chaque jour et chaque opportunité ont leur propre graine aléatoire. Toute la vie
d'une opportunité (étapes, durées, issue, activités) est tirée dès sa création, puis on
« regarde » où elle en est à la date de référence. Relancer le générateur un autre jour ne
change donc pas le passé : de nouvelles opportunités apparaissent et celles en cours avancent
(ou se clôturent), exactement comme dans un vrai CRM.

Règles de cohérence (vérifiées par controles()) :
  - Étape et statut concordent (Closed-Won <=> Won, Closed-Lost <=> Lost, sinon Open)
  - Date de clôture seulement pour les affaires clôturées, toujours après la création
  - Sales_Cycle_Days = Close_Date - Created_Date (affaires clôturées), vide sinon
  - Probabilité alignée sur l'étape (100 % gagnée, 0 % perdue)
  - Motif de perte et concurrent seulement pour les affaires perdues
  - Une seule devise (EUR)
  - Aucun commercial n'a d'affaire avant sa date d'embauche
  - Un compte garde toujours le même secteur, la même région et la même catégorie
  - Activités liées à une opportunité existante, du même commercial, datées entre la création
    et la clôture (ou la date de référence)
  - Entonnoir : une ligne par étape atteinte, effectifs décroissants d'une étape à l'autre

Noms de colonnes et valeurs en anglais : ce sont ceux qu'attend le classeur Tableau,
qui les traduit par des alias.
"""
from __future__ import annotations
import datetime as dt
import numpy as np
import pandas as pd

STAGES = ["Lead", "Qualified", "Proposal", "Negotiation"]
PROBA_ETAPE = {"Lead": 10, "Qualified": 25, "Proposal": 50, "Negotiation": 75}
DUREE_ETAPE = {"Lead": 20, "Qualified": 28, "Proposal": 35, "Negotiation": 25}   # jours (moyenne)
PASSAGE = {"Lead": 0.70, "Qualified": 0.72, "Proposal": 0.70, "Negotiation": 0.68}

# date d'embauche fixe et niveau de performance de chaque commercial
COMMERCIAUX = {
    "David Kim": ("2017-02-15", 1.15), "Mia Patel": ("2021-08-02", 1.07), "Alice Smith": ("2022-01-10", 1.04),
    "Clara Lee": ("2022-03-07", 1.02), "Olivia Green": ("2022-11-14", 1.00), "Noah Davis": ("2024-01-08", 0.97),
    "Frank Chen": ("2024-12-02", 0.94), "Sam Wilson": ("2025-02-03", 0.93), "Emma Brown": ("2026-01-12", 0.86),
    "Bob Johnson": ("2026-07-27", 0.82),
}
REGIONS = {"EMEA": 0.45, "North America": 0.30, "APAC": 0.15, "LATAM": 0.10}
SECTEURS = ["Tech", "Finance", "Healthcare", "Manufacturing", "Retail"]
CATEGORIES = {"Enterprise": 0.25, "Mid-Market": 0.40, "SMB": 0.35}
MONTANT_MOYEN = {"Enterprise": 420_000, "Mid-Market": 150_000, "SMB": 45_000}
GAMMES = {"Software": (0.38, 1.00), "Hardware": (0.22, 1.25), "Consulting": (0.22, 0.85), "Support": (0.18, 0.55)}
CAMPAGNES = {"Q1 Launch": [1, 2, 3], "Spring Webinar": [3, 4, 5, 6], "Data Summit": [6, 9, 10],
             "Cyber Week": [11, 12], "Referral Program": list(range(1, 13))}
SOURCES = {"Inbound": 0.30, "Outbound": 0.25, "Referral": 0.15, "Event": 0.18, "Partner": 0.12}
TYPES_AFFAIRE = {"New Business": 0.55, "Upsell": 0.25, "Renewal": 0.20}
BONUS_TYPE = {"New Business": 0.95, "Upsell": 1.08, "Renewal": 1.20}
MOTIFS_PERTE = {"Price Too High": 0.28, "Better Competitor Offer": 0.24, "No Budget": 0.20,
                "Poor Fit": 0.15, "Customer Unresponsive": 0.13}
CONCURRENTS = ["Acme Corp", "Globex", "Initech", "Umbrella", "Cyberdyne"]
ACTIVITES = {
    "Email": ((5, 10), ["Follow-up email", "Email with Manager", "Email with CFO", "Email with CEO"]),
    "Call": ((8, 15), ["Discovery call", "Call with Manager", "Call with CFO", "Call with CEO", "Procurement call"]),
    "Meeting": ((12, 20), ["Meeting with Manager", "Meeting with CFO", "Meeting with CEO", "Pricing discussion", "Contract review"]),
    "Demo": ((18, 25), ["Demo with Manager", "Demo with CFO", "Demo with CEO", "Technical deep dive"]),
}
ACTIVITES_PAR_ETAPE = {"Lead": {"Email": .55, "Call": .45}, "Qualified": {"Call": .5, "Meeting": .3, "Email": .2},
                       "Proposal": {"Demo": .45, "Meeting": .35, "Email": .2}, "Negotiation": {"Meeting": .55, "Call": .3, "Email": .15}}
PREFIXES = ["Nimbus", "Vertex", "Pioneer", "Helix", "Quanta", "Boreal", "Lumen", "Sorel", "Altis", "Kestrel",
            "Orvia", "Talwyn", "Zephyr", "Marlo", "Brisa", "Cobalt", "Duna", "Ferral", "Gallia", "Ivory"]
SUFFIXES = ["Systems", "Partners", "Analytics", "Industries", "Group", "Labs", "Holdings", "Networks", "Logistics", "Health"]

COLONNES_PIPELINE = [
    "Opportunity_ID", "Opportunity_Name", "Sales_Rep", "Region", "Product_Line", "Industry", "Stage", "Deal_Size",
    "Win_Probability", "Created_Date", "Last_Activity_Date", "Expected_Close_Date", "Close_Date", "Days_in_Stage",
    "Account_Name", "Account_Tier", "Lead_Source", "Forecast_Category", "Deal_Type", "Quota_Contribution",
    "Reason_Lost", "Competitor_Name", "Campaign_Name", "Currency", "Is_Stalled", "Deal_Status",
    "Rep_Tenure_Months", "Sales_Cycle_Days"]


def _choix(rng, d):
    k = list(d); p = np.array(list(d.values()), dtype=float)
    return k[int(rng.choice(len(k), p=p / p.sum()))]


def _comptes(graine):
    rng = np.random.default_rng([graine, 1])
    noms = [f"{p} {s}" for p in PREFIXES for s in SUFFIXES]
    noms = [noms[i] for i in rng.permutation(len(noms))[:120]]
    return [{"Account_Name": n, "Industry": SECTEURS[int(rng.integers(len(SECTEURS)))],
             "Region": _choix(rng, REGIONS), "Account_Tier": _choix(rng, CATEGORIES)} for n in noms]


def _intensite(jour, annee_debut, nb_par_an, croissance):
    """Nombre moyen d'opportunités créées ce jour-là (saisonnalité, week-end, croissance)."""
    saison = 1 + 0.25 * np.sin(jour.timetuple().tm_yday / 365.25 * 2 * np.pi - 1.2)
    semaine = 0.15 if jour.weekday() >= 5 else 1.0
    tendance = (1 + croissance) ** (jour.year - annee_debut)
    return nb_par_an / 261 * saison * semaine * tendance          # ~261 jours ouvrés par an


def _vie_opportunite(rng, cree, skill, type_aff):
    """Tire toute la vie de l'opportunité : [(étape, début, fin)], issue, date de clôture."""
    t, hist, issue = cree, [], None
    for etape in STAGES:
        duree = max(1, int(rng.gamma(2.0, DUREE_ETAPE[etape] / 2.0) / (0.85 + 0.15 * skill)))
        if rng.random() < 0.06:                                    # affaire qui s'enlise
            duree *= int(rng.integers(5, 12))
        fin = t + dt.timedelta(days=duree)
        hist.append((etape, t, fin))
        t = fin
        if rng.random() > min(0.95, PASSAGE[etape] * skill * BONUS_TYPE[type_aff]):
            issue = "Lost"; break
    return hist, (issue or "Won"), t


def generer(date_reference=None, annee_debut: int = 2025, nb_opportunites_par_an: int = 1050,
            croissance: float = 0.12, graine: int = 42):
    """Renvoie (pipeline, entonnoir, activites, evaluation) à la date de référence."""
    ref = date_reference or dt.date.today()
    if isinstance(ref, (pd.Timestamp, dt.datetime)): ref = ref.date()
    debut = dt.date(annee_debut, 1, 1)
    comptes = _comptes(graine)
    embauche = {r: dt.date.fromisoformat(d) for r, (d, _) in COMMERCIAUX.items()}

    lignes, entonnoir, activites = [], [], []
    jour = debut
    while jour <= ref:
        rng_j = np.random.default_rng([graine, jour.toordinal()])
        n = int(rng_j.poisson(_intensite(jour, annee_debut, nb_opportunites_par_an, croissance)))
        for k in range(n):
            rng = np.random.default_rng([graine, jour.toordinal(), k])
            oid = f"OPP-{jour:%Y%m%d}-{k + 1:02d}"
            dispo = [r for r in COMMERCIAUX if embauche[r] <= jour]
            rep = dispo[int(rng.integers(len(dispo)))]
            skill = COMMERCIAUX[rep][1]
            compte = comptes[int(rng.integers(len(comptes)))]
            gamme = _choix(rng, {g: v[0] for g, v in GAMMES.items()})
            type_aff = _choix(rng, TYPES_AFFAIRE)
            source = _choix(rng, SOURCES)
            camp = [c for c, m in CAMPAGNES.items() if jour.month in m]
            campagne = camp[int(rng.integers(len(camp)))]
            montant = int(round(rng.lognormal(np.log(MONTANT_MOYEN[compte["Account_Tier"]] * GAMMES[gamme][1]), 0.45), -2))
            hist, issue, cloture = _vie_opportunite(rng, jour, skill, type_aff)
            motif = _choix(rng, MOTIFS_PERTE)
            concurrent = CONCURRENTS[int(rng.integers(len(CONCURRENTS)))]

            # activités de toute la vie de l'affaire (tirées maintenant, révélées jusqu'à la date de référence)
            acts = []
            for etape, e_in, e_out in hist:
                for _ in range(int(rng.integers(1, 4)) + (1 if skill > 1.0 else 0)):
                    d = e_in + dt.timedelta(days=int(rng.integers(0, max(0, (e_out - e_in).days) + 1)))
                    typ = _choix(rng, ACTIVITES_PAR_ETAPE[etape])
                    (smin, smax), notes = ACTIVITES[typ]
                    score = int(np.clip(round(int(rng.integers(smin, smax + 1)) * (0.9 + 0.1 * skill)), 5, 25))
                    acts.append((d, typ, score, notes[int(rng.integers(len(notes)))]))

            # ---- état à la date de référence
            ferme = cloture <= ref
            vues = [h for h in hist if h[1] <= ref]
            etape_act, entree, _ = vues[-1]
            if ferme:
                statut = issue
                stage = "Closed-Won" if issue == "Won" else "Closed-Lost"
                proba, jours_etape, close, cycle = (100 if issue == "Won" else 0), 0, cloture, (cloture - jour).days
                prevue = cloture
                prevision = "Closed" if issue == "Won" else "Omitted"
            else:
                statut, stage, proba = "Open", etape_act, PROBA_ETAPE[etape_act]
                jours_etape, close, cycle = (ref - entree).days, None, None
                reste = sum(DUREE_ETAPE[s] for s in STAGES[STAGES.index(etape_act):])
                prevue = max(ref + dt.timedelta(days=7), entree + dt.timedelta(days=reste))
                prevision = {"Negotiation": "Commit", "Proposal": "Best Case"}.get(etape_act, "Pipeline")
            perdue = statut == "Lost"
            visibles = [a for a in acts if a[0] <= min(ref, cloture)]
            derniere = max([a[0] for a in visibles], default=jour)
            tenure = (jour.year - embauche[rep].year) * 12 + jour.month - embauche[rep].month
            ligne = {
                "Opportunity_ID": oid, "Opportunity_Name": f"{compte['Account_Name']} - {gamme} ({type_aff})",
                "Sales_Rep": rep, "Region": compte["Region"], "Product_Line": gamme, "Industry": compte["Industry"],
                "Stage": stage, "Deal_Size": montant, "Win_Probability": proba, "Created_Date": jour,
                "Last_Activity_Date": derniere, "Expected_Close_Date": prevue, "Close_Date": close,
                "Days_in_Stage": jours_etape, "Account_Name": compte["Account_Name"], "Account_Tier": compte["Account_Tier"],
                "Lead_Source": source, "Forecast_Category": prevision, "Deal_Type": type_aff,
                "Quota_Contribution": round(montant * proba / 100, 2),
                "Reason_Lost": motif if perdue else None,
                "Competitor_Name": concurrent if perdue and motif in ("Better Competitor Offer", "Price Too High") else None,
                "Campaign_Name": campagne, "Currency": "EUR", "Is_Stalled": bool(statut == "Open" and jours_etape > 30),
                "Deal_Status": statut, "Rep_Tenure_Months": max(0, tenure), "Sales_Cycle_Days": cycle,
            }
            lignes.append(ligne)
            # entonnoir : une ligne par étape atteinte (+ une ligne de clôture)
            for etape, e_in, e_out in vues:
                entonnoir.append({**ligne, "Stage": etape, "Days_in_Stage": (min(e_out, ref) - e_in).days})
            if ferme:
                entonnoir.append({**ligne, "Days_in_Stage": 0})
            for j, (d, typ, score, note) in enumerate(sorted(visibles, key=lambda a: a[0]), start=1):
                activites.append({"Activity_ID": f"ACT-{oid[4:]}-{j:02d}", "Sales_Rep": rep, "Opportunity_ID": oid,
                                  "Activity_Type": typ, "Activity_Date": d, "Activity_Score": score, "Activity_Notes": note})
        jour += dt.timedelta(days=1)

    pipeline = pd.DataFrame(lignes, columns=COLONNES_PIPELINE)
    entonnoir = pd.DataFrame(entonnoir, columns=COLONNES_PIPELINE)
    activites = pd.DataFrame(activites).sort_values(["Activity_Date", "Activity_ID"]).reset_index(drop=True)
    evaluation = _evaluation(pipeline, activites, ref)
    return pipeline, entonnoir, activites, evaluation


def _evaluation(pipeline, activites, ref):
    """Note et commentaire déduits des résultats réels de l'année de référence."""
    an = pipeline[pd.to_datetime(pipeline.Created_Date).dt.year == ref.year]
    clos = an[an.Deal_Status != "Open"]
    taux = clos.groupby("Sales_Rep").Deal_Status.apply(lambda s: (s == "Won").mean())
    act = activites[pd.to_datetime(activites.Activity_Date).dt.year == ref.year].groupby("Sales_Rep").Activity_Score.sum()
    score = (taux.rank(pct=True) + act.reindex(taux.index).fillna(0).rank(pct=True)) / 2
    rows = []
    for rep, (date_emb, _) in COMMERCIAUX.items():
        emb = dt.date.fromisoformat(date_emb)
        tenure = (ref.year - emb.year) * 12 + ref.month - emb.month
        band = "new" if tenure < 12 else "mid" if tenure < 36 else "experienced" if tenure < 96 else "veteran"
        s = score.get(rep, 0)
        note = "Outstanding" if s >= 0.75 else "Needs Improvement" if s < 0.30 else "Meets Expectations"
        commentaire = {"Outstanding": "Trusted mentor, shaping future stars.",
                       "Needs Improvement": "Still learning the ropes, needs sharper focus."}.get(
            note, "Steady and reliable, though could aim higher." if band in ("experienced", "veteran")
            else "Shows promise, but still needs consistency.")
        rows.append({"Sales_Rep": rep, "Band": band, "Rep_Tenure_Months": tenure,
                     "Appraisal_Feedback": commentaire, "Appraisal_Rating": note})
    return pd.DataFrame(rows)


def controles(pipeline, entonnoir, activites, evaluation, afficher=True):
    """Vérifie les règles de cohérence ; lève une erreur si l'une échoue."""
    p = pipeline
    ferme = p.Deal_Status != "Open"
    cd, cr = pd.to_datetime(p.Close_Date), pd.to_datetime(p.Created_Date)
    a = activites.merge(p[["Opportunity_ID", "Sales_Rep", "Created_Date"]], on="Opportunity_ID", suffixes=("", "_o"))
    cpt = entonnoir[entonnoir.Stage.isin(STAGES)].groupby("Stage").size().reindex(STAGES)
    regles = {
        "Identifiants uniques": p.Opportunity_ID.is_unique and activites.Activity_ID.is_unique,
        "Étape et statut concordants": ((p.Stage == "Closed-Won") == (p.Deal_Status == "Won")).all()
                                       and ((p.Stage == "Closed-Lost") == (p.Deal_Status == "Lost")).all(),
        "Date de clôture seulement si clôturée": (p.Close_Date.notna() == ferme).all(),
        "Clôture après création": (cd[ferme] >= cr[ferme]).all(),
        "Cycle = clôture - création": (p.Sales_Cycle_Days[ferme] == (cd[ferme] - cr[ferme]).dt.days).all(),
        "Motif de perte seulement si perdue": (p.Reason_Lost.notna() == (p.Deal_Status == "Lost")).all(),
        "Probabilité 100 % / 0 % si clôturée": (p.Win_Probability[p.Deal_Status == "Won"] == 100).all()
                                               and (p.Win_Probability[p.Deal_Status == "Lost"] == 0).all(),
        "Une seule devise": p.Currency.nunique() == 1,
        "Un compte = des attributs uniques": (p.groupby("Account_Name")[["Industry", "Region", "Account_Tier"]].nunique() == 1).all().all(),
        "Pas d'affaire avant l'embauche": all(pd.to_datetime(p[p.Sales_Rep == r].Created_Date).min() >= pd.Timestamp(d)
                                              for r, (d, _) in COMMERCIAUX.items() if (p.Sales_Rep == r).any()),
        "Activités liées à une opportunité du même commercial": len(a) == len(activites) and (a.Sales_Rep == a.Sales_Rep_o).all(),
        "Activités après la création": (pd.to_datetime(a.Activity_Date) >= pd.to_datetime(a.Created_Date)).all(),
        "Entonnoir : une ligne Prospect par opportunité": (entonnoir[entonnoir.Stage == "Lead"].Opportunity_ID.sort_values().tolist()
                                                          == p.Opportunity_ID.sort_values().tolist()),
        "Entonnoir : effectifs décroissants": bool((cpt.diff().dropna() <= 0).all()),
        "10 commerciaux évalués": len(evaluation) == len(COMMERCIAUX),
    }
    if afficher:
        for nom, ok in regles.items():
            print(("OK    " if ok else "ÉCHEC "), nom)
    if not all(regles.values()):
        raise ValueError("Données incohérentes : " + ", ".join(k for k, v in regles.items() if not v))
    return True


FEUILLES = {"pipeline": "Sales Pipeline Executive Final", "entonnoir": "Sales Pipeline Funnel",
            "activites": "Activities", "evaluation": "Appraisal"}


def exporter_excel(pipeline, entonnoir, activites, evaluation, chemin):
    """Classeur Excel avec les 4 feuilles lues par Tableau."""
    with pd.ExcelWriter(chemin, engine="openpyxl") as xl:
        pipeline.to_excel(xl, sheet_name=FEUILLES["pipeline"], index=False)
        entonnoir.to_excel(xl, sheet_name=FEUILLES["entonnoir"], index=False)
        activites.to_excel(xl, sheet_name=FEUILLES["activites"], index=False)
        evaluation.to_excel(xl, sheet_name=FEUILLES["evaluation"], index=False)


def exporter_google_sheets(tables: dict, id_classeur, fichier_cle_service):
    """Envoie les tables dans un Google Sheets (Tableau Public le relit une fois par jour)."""
    import gspread
    sh = gspread.service_account(filename=fichier_cle_service).open_by_key(id_classeur)
    for nom, df in tables.items():
        try:
            ws = sh.worksheet(nom); ws.clear()
        except gspread.WorksheetNotFound:
            ws = sh.add_worksheet(nom, rows=len(df) + 10, cols=len(df.columns) + 2)
        valeurs = [list(df.columns)] + df.astype(object).where(df.notna(), "").astype(str).values.tolist()
        ws.update(valeurs, value_input_option="USER_ENTERED")
