# Corrections apportées au classeur d'origine

*English version: [kpi_fixes.md](kpi_fixes.md)*

## Indicateurs

| Indicateur | Avant | Problème | Après |
|---|---|---|---|
| Taux de réussite | gagnées / toutes les opportunités | les affaires en cours sont comptées, d'où un taux sous-estimé | gagnées / (gagnées + perdues) |
| Cycle de vente | moyenne de `Days_in_Stage` des affaires ouvertes | mesure l'âge dans l'étape, pas un cycle | moyenne de clôture − création, affaires clôturées |
| Pipeline pondéré → **Valeur attendue** | `SUM(Quota_Contribution)` sur les affaires ouvertes, comparé à N-1 | les affaires créées en N-1 sont presque toutes clôturées, d'où des variations de +800 % | Σ montant × probabilité (100 % gagnée, 0 % perdue), toutes les opportunités créées |
| Valeur totale du pipeline → **Opportunités créées** | affaires ouvertes créées dans l'année, comparées à N-1 | même biais : +1 300 % | montant de toutes les opportunités créées, comparé à la même période de N-1 |
| Couverture du pipeline | montant YTD / quota, filtré sur les affaires ouvertes | inclut gagnées et perdues ; le filtre annulait le calcul | affaires en cours / (quota − gagné clôturé dans l'année) ; à risque si < 3 (et non ≤ 3) |
| Entonnoir | nombre d'affaires **actuellement** dans chaque étape | la colonne « Clôturée » dépassait les autres (+393 %) | nombre d'affaires ayant **atteint** chaque étape (source « entonnoir ») |
| Jours moyens par étape | durée du cycle (vide pour les étapes ouvertes) | « >4 valeurs null » | jours réellement passés dans chaque étape ; ordre Prospect → Négociation corrigé |

## Affichage
- Traduction de tous les textes : titres, info-bulles, documentation, noms de champs, paramètres et valeurs, y compris les membres du groupe d'étapes (Prospect… Clôturée).
- Titres raccourcis pour ne pas déborder : « Cycle de vente moyen », « Meilleur score d'activité ». Sous-titres des KPI au format « en hausse de X vs N-1 ».
- « Cumul annuel au … » : la date est calculée à partir de la dernière date de création et affichée dans le titre d'une feuille masquée, ce qui évite qu'elle soit tronquée.
- Crédit « Adapté par : » élargi. Ligne du quota renommée « Quota commercial ». Formats en euros.

- Feuille de brouillon « Table » supprimée (décembre 2026). C'était la seule feuille absente des tableaux de bord, et elle restait visible en onglet. Les 71 autres feuilles sont toutes utilisées par les tableaux de bord et restent masquées.

## Données
Les données d'origine, générées avec ChatGPT, étaient incohérentes : étape et statut contradictoires, dates de clôture antérieures à la création, trois devises additionnées.

Elles sont remplacées par un générateur stable, `Code/generateur.py`, qui applique 15 contrôles bloquants avant toute écriture.

## Documentation bilingue (décembre 2026)
`Docs/construire_documentation.py` produit un PDF français et un PDF anglais. `README2.md`, `Docs/data_dictionary.md`, `Docs/kpi_fixes.md`, `Docs/publishing_guide.md` et `Portfolio/project_description_EN.md` sont les versions anglaises des documents.

## Limite connue
Les KPI « YTD » filtrent sur la date de création. Les affaires récentes n'ont pas encore eu le temps de se clôturer, ce qui fait baisser le taux de réussite et la valeur gagnée face à N-1.

Pour corriger ce biais, il faudrait filtrer les affaires gagnées sur leur date de clôture. C'est une bonne question à préparer pour un entretien.
