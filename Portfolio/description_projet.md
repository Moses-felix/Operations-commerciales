# Opérations commerciales GTM — Tableau

*English version: [project_description_EN.md](project_description_EN.md)*

## Texte court (carte du portfolio)
Pipeline, conversion et activité de 10 commerciaux. KPI corrigés, données Python cohérentes actualisées chaque jour par une tâche planifiée.

## Texte long (page projet, Tableau Public, GitHub)
**Contexte.** Une direction commerciale veut savoir si son pipeline suffit pour atteindre le quota, où les affaires ralentissent et quels commerciaux accompagner.

**Ce que j'ai fait.**
- **Adaptation** en français d'un dashboard Tableau de référence (design original : Michael Fajemilehin, Viz of the Day).
- **Audit et correction de 7 indicateurs** :
  - taux de réussite calculé sans les affaires en cours ;
  - cycle de vente mesuré de la création à la clôture ;
  - valeur attendue = montant × probabilité ;
  - couverture calculée sur le quota restant ;
  - entonnoir cumulatif ;
  - jours moyens par étape ;
  - comparaisons N-1 sans biais.
- **Données simulées en Python** : 2 300 opportunités, 14 000 activités, 10 commerciaux. Le générateur est *stable* : le passé ne change jamais, les affaires en cours avancent chaque jour. 15 contrôles de cohérence bloquent l'écriture en cas d'erreur.
- **Automatisation** : une tâche planifiée Windows exécute le notebook, met à jour les extraits du `.twbx` avec l'API Hyper, puis copie les données vers OneDrive. Le tout est journalisé, avec 7 sauvegardes conservées.
- **Documentation** en français et en anglais (PDF et Markdown).

**Résultats (données au 04/12/2026).** Quota atteint à 78 %, couverture du pipeline de 3,6×, cycle de vente raccourci de 87 à 63 jours, et +12 % d'opportunités créées par rapport à N-1.

**Outils.** Tableau Desktop Public Edition, Python (pandas, numpy, Tableau Hyper API, ReportLab), Excel, Planificateur de tâches Windows, OneDrive.

## Questions d'entretien à préparer
1. Pourquoi le taux de réussite doit-il exclure les affaires en cours ?
2. Pourquoi comparer un « pipeline ouvert » à N-1 donnait-il +1 300 % ?
3. Comment le générateur garantit-il que le passé ne change pas d'un jour à l'autre ?
4. Quelle limite reste-t-il ? Les KPI YTD filtrent sur la date de création : comment la corriger ?
