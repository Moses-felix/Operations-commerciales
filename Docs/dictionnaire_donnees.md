# Dictionnaire de données — `Data Source/Pipeline_commercial.xlsx`

*English version: [data_dictionary.md](data_dictionary.md)*

Les noms de colonnes et les valeurs restent en anglais, car ce sont ceux qu'attend le classeur Tableau. Les libellés français sont des alias définis dans Tableau.

## Feuille `Sales Pipeline Executive Final` — une ligne par opportunité

| Colonne | Libellé Tableau | Règle |
|---|---|---|
| Opportunity_ID | ID opportunité | `OPP-AAAAMMJJ-NN` (date de création + rang du jour), unique et stable |
| Opportunity_Name | Opportunité | Compte - Gamme (Type d'affaire) |
| Sales_Rep | Commercial | 10 commerciaux ; aucune affaire avant la date d'embauche |
| Region / Industry / Account_Tier | Région / Secteur / Catégorie de compte | fixés par compte |
| Account_Name | Compte | 120 comptes fictifs |
| Product_Line | Gamme de produits | Software, Hardware, Consulting, Support |
| Stage | Étape | Lead, Qualified, Proposal, Negotiation, Closed-Won, Closed-Lost |
| Deal_Status | Statut | Won ⇔ Closed-Won ; Lost ⇔ Closed-Lost ; sinon Open |
| Deal_Size | Montant (€) | dépend de la catégorie de compte et de la gamme |
| Win_Probability | Probabilité de gain (%) | Lead 10, Qualified 25, Proposal 50, Negotiation 75 ; 100 si gagnée, 0 si perdue |
| Created_Date | Date de création | du 1er janvier de `ANNEE_DEBUT` à la date de référence |
| Close_Date | Date de clôture | seulement si clôturée ; toujours ≥ création |
| Expected_Close_Date | Clôture prévue | = clôture si clôturée ; estimation sinon |
| Last_Activity_Date | Dernière activité | dernière activité visible à la date de référence |
| Days_in_Stage | Jours dans l'étape | jours passés dans l'étape actuelle (0 si clôturée) |
| Sales_Cycle_Days | Durée du cycle (jours) | clôture − création ; vide si en cours |
| Is_Stalled | Bloquée | en cours et plus de 30 jours dans l'étape |
| Lead_Source | Source du prospect | Inbound, Outbound, Referral, Event, Partner |
| Campaign_Name | Campagne | campagne active le mois de création |
| Deal_Type | Type d'affaire | New Business, Upsell, Renewal |
| Forecast_Category | Catégorie de prévision | Pipeline, Best Case, Commit (en cours) ; Closed (gagnée) ; Omitted (perdue) |
| Quota_Contribution | Contribution au quota | montant × probabilité de gain |
| Reason_Lost | Motif de perte | seulement si perdue |
| Competitor_Name | Concurrent | seulement si perdue à cause du prix ou d'une offre concurrente |
| Currency | Devise | toujours EUR |
| Rep_Tenure_Months | Ancienneté (mois) | ancienneté du commercial à la création de l'affaire |

## Feuille `Sales Pipeline Funnel` — une ligne par étape atteinte
Mêmes colonnes que la feuille précédente. Une opportunité a une ligne pour chaque étape qu'elle a atteinte, plus une ligne Closed-Won ou Closed-Lost si elle est clôturée.

Dans cette feuille, `Days_in_Stage` donne le nombre de jours passés dans **cette** étape. Elle alimente l'entonnoir, le nombre moyen de jours par étape et les montants dans l'entonnoir.

## Feuille `Activities` — une ligne par activité

| Colonne | Règle |
|---|---|
| Activity_ID | `ACT-AAAAMMJJ-NN-AA`, unique et stable |
| Opportunity_ID / Sales_Rep | opportunité existante, même commercial |
| Activity_Type | Email, Call, Meeting, Demo (selon l'étape) |
| Activity_Date | pendant l'étape concernée ; jamais après la clôture ni après la date de référence |
| Activity_Score | Email 5–10, Call 8–15, Meeting 12–20, Demo 18–25 (ajusté selon le niveau du commercial) |
| Activity_Notes | cohérent avec le type d'activité |

## Feuille `Appraisal` — une ligne par commercial

| Colonne | Règle |
|---|---|
| Band | new < 12 mois, mid < 36, experienced < 96, veteran ≥ 96 |
| Rep_Tenure_Months | ancienneté à la date de référence |
| Appraisal_Rating | rang combiné du taux de réussite et du score d'activité de l'année |
| Appraisal_Feedback | dépend de la note et de l'expérience |
