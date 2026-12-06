# Data dictionary — `Data Source/Pipeline_commercial.xlsx`

*Version française : [dictionnaire_donnees.md](dictionnaire_donnees.md)*

Column names and values stay in English, as the Tableau workbook expects them. The French labels are aliases defined in Tableau.

## Sheet `Sales Pipeline Executive Final` — one row per opportunity

| Column | Tableau label (FR) | Rule |
|---|---|---|
| Opportunity_ID | ID opportunité | `OPP-YYYYMMDD-NN` (creation date + rank within the day), unique and stable |
| Opportunity_Name | Opportunité | Account - Product line (Deal type) |
| Sales_Rep | Commercial | 10 sales reps; no deal before the hire date |
| Region / Industry / Account_Tier | Région / Secteur / Catégorie de compte | fixed per account |
| Account_Name | Compte | 120 fictional accounts |
| Product_Line | Gamme de produits | Software, Hardware, Consulting, Support |
| Stage | Étape | Lead, Qualified, Proposal, Negotiation, Closed-Won, Closed-Lost |
| Deal_Status | Statut | Won ⇔ Closed-Won; Lost ⇔ Closed-Lost; otherwise Open |
| Deal_Size | Montant (€) | depends on account tier and product line |
| Win_Probability | Probabilité de gain (%) | Lead 10, Qualified 25, Proposal 50, Negotiation 75; 100 if won, 0 if lost |
| Created_Date | Date de création | from January 1 of `ANNEE_DEBUT` to the reference date |
| Close_Date | Date de clôture | only if closed; always ≥ creation |
| Expected_Close_Date | Clôture prévue | = close date if closed; estimate otherwise |
| Last_Activity_Date | Dernière activité | last activity visible at the reference date |
| Days_in_Stage | Jours dans l'étape | days spent in the current stage (0 if closed) |
| Sales_Cycle_Days | Durée du cycle (jours) | close − creation; empty if open |
| Is_Stalled | Bloquée | open and more than 30 days in the stage |
| Lead_Source | Source du prospect | Inbound, Outbound, Referral, Event, Partner |
| Campaign_Name | Campagne | campaign active in the creation month |
| Deal_Type | Type d'affaire | New Business, Upsell, Renewal |
| Forecast_Category | Catégorie de prévision | Pipeline, Best Case, Commit (open); Closed (won); Omitted (lost) |
| Quota_Contribution | Contribution au quota | amount × win probability |
| Reason_Lost | Motif de perte | only if lost |
| Competitor_Name | Concurrent | only if lost on price or to a competing offer |
| Currency | Devise | always EUR |
| Rep_Tenure_Months | Ancienneté (mois) | rep's tenure when the deal was created |

## Sheet `Sales Pipeline Funnel` — one row per stage reached
Same columns as the previous sheet. An opportunity has one row for each stage it reached, plus a Closed-Won or Closed-Lost row if it is closed.

In this sheet, `Days_in_Stage` gives the number of days spent in **that** stage. It feeds the funnel, the average days per stage and the amounts in the funnel.

## Sheet `Activities` — one row per activity

| Column | Rule |
|---|---|
| Activity_ID | `ACT-YYYYMMDD-NN-AA`, unique and stable |
| Opportunity_ID / Sales_Rep | existing opportunity, same rep |
| Activity_Type | Email, Call, Meeting, Demo (depending on the stage) |
| Activity_Date | during the relevant stage; never after close or after the reference date |
| Activity_Score | Email 5–10, Call 8–15, Meeting 12–20, Demo 18–25 (adjusted for the rep's level) |
| Activity_Notes | consistent with the activity type |

## Sheet `Appraisal` — one row per sales rep

| Column | Rule |
|---|---|
| Band | new < 12 months, mid < 36, experienced < 96, veteran ≥ 96 |
| Rep_Tenure_Months | tenure at the reference date |
| Appraisal_Rating | combined rank of the year's win rate and activity score |
| Appraisal_Feedback | depends on rating and experience |
