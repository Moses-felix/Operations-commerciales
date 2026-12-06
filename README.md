# Opérations commerciales GTM — Projet Tableau en français

*English version: [README2.md](README2.md)*

**Dashboard en ligne : [Tableau Public](https://public.tableau.com/views/Operations_commerciales_GTM/Santdupipeline)**

Ce projet est un tableau de bord commercial dans Tableau, organisé en trois pages : Santé du pipeline, Commerciaux et Documentation. Ses données sont simulées en Python. Elles sont cohérentes, stables d'un jour à l'autre et actualisées chaque jour par une tâche planifiée, qui copie ensuite les données dans OneDrive.

> Design original : **Michael Fajemilehin** (*Sales Operation Dashboard*, Viz of the Day, Tableau Public).
> Adaptation, traduction, correction des KPI, données et automatisation : **Moise Hounmenou**.

## 1. Démarrer (5 minutes)

1. Copiez le dossier où vous voulez, par exemple `D:\A_PROJET\Operations_commerciales_dashboard\`.
2. Installez **Tableau Desktop Public Edition** (gratuite). La *Free Edition* ne permet pas de publier sur Tableau Public.
3. Double-cliquez sur **`Operations_commerciales_GTM_FR.twbx`**. Les données sont déjà incluses.
4. Si Tableau demande où se trouvent les données, ou si vous voulez actualiser depuis Excel : menu *Données* → pour **chacune des deux sources** → *Modifier la connexion* → choisissez `Data Source\Pipeline_commercial.xlsx`.
   - Source « Pipeline commercial » : feuilles `Sales Pipeline Executive Final`, `Activities`, `Appraisal`.
   - Source « entonnoir » : feuilles `Sales Pipeline Funnel`, `Activities`, `Appraisal`.

## 2. Contenu

```
Operations_commerciales_dashboard/
├── Operations_commerciales_GTM_FR.twbx     ← classeur à ouvrir (données incluses)
├── README.md · README2.md                  ← ce fichier (FR) et sa version anglaise
├── Code/
│   ├── Mise_a_jour_donnees_Pipeline.ipynb  ← génération + contrôles + sauvegarde + écriture + résumé
│   ├── generateur.py                       ← règles de simulation et 15 contrôles de cohérence
│   ├── run_notebook.py                     ← exécute le notebook sans Jupyter (--set, --simulation)
│   ├── actualiser_twbx.py                  ← met à jour les extraits DANS le .twbx (sans ouvrir Tableau)
│   ├── cron_pipeline.bat                   ← tâche quotidienne : notebook → .twbx → copie OneDrive
│   ├── installer_tache_planifiee.bat       ← crée la tâche Windows (tous les jours à 00:15)
│   └── requirements.txt
├── Data Source/
│   ├── Pipeline_commercial.xlsx            ← 4 feuilles lues par Tableau
│   ├── csv/                                ← mêmes tables en CSV
│   └── Sauvegardes/                        ← anciennes versions (7 gardées, exclues de OneDrive)
├── Docs/
│   ├── Documentation_Operations_commerciales_FR.pdf · …_EN.pdf
│   ├── construire_documentation.py         ← regénère les deux PDF avec vos captures
│   ├── dictionnaire_donnees.md · corrections_kpi.md · guide_publication.md   (FR)
│   └── data_dictionary.md · kpi_fixes.md · publishing_guide.md               (EN)
├── Ecrans/                                 ← vos captures (voir Ecrans/LISEZMOI.md)
├── Images/                                 ← photo de l'auteur
├── Portfolio/                              ← carte projet, code d'intégration, textes FR et EN
└── Automatisation/                         ← option GitHub Actions + Google Sheets
```

## 3. Mise à jour automatique (tâche planifiée)

1. Créez l'environnement Python une seule fois. Dans un terminal ouvert dans le dossier `Code` :
   ```bat
   D:\A_PROJET\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
2. Ouvrez `Code\cron_pipeline.bat` et adaptez les deux lignes de la partie **A ADAPTER** :
   - `PYTHON` : chemin de votre venv (`D:\A_PROJET\.venv\Scripts\python.exe` par défaut) ;
   - `DOSSIER_ONEDRIVE` : dossier OneDrive (`Fichier_Tableau` par défaut, à côté de votre `Fichier_Power_BI`).
3. Testez sans rien écrire : `cron_pipeline.bat --simulation`, puis lisez `Code\log_pipeline.txt`.
4. Double-cliquez sur **`installer_tache_planifiee.bat`** : la tâche « Tableau - Pipeline commercial » se lance chaque jour à 00:15.

Chaque exécution suit cinq étapes :
1. Le notebook ajoute les opportunités du jour, fait avancer les affaires en cours et vérifie la cohérence des données.
2. Il sauvegarde l'ancien Excel, puis écrit le nouveau.
3. `actualiser_twbx.py` met à jour les données à l'intérieur du `.twbx`. Il saute cette étape si le classeur est ouvert dans Tableau.
4. `robocopy` copie `Data Source` vers `%OneDrive%\Fichier_Tableau\Operations_commerciales_dashboard\Data Source`.
5. Le résultat est inscrit dans `Code\log_pipeline.txt`. Codes de retour : 0 = OK, 1 = notebook, 2 = extraits, 3 = OneDrive.

**À savoir.** Tableau Public ne lit ni OneDrive ni vos fichiers locaux. Après la mise à jour, ouvrez le `.twbx` et republiez-le (*Serveur > Tableau Public > Enregistrer*). Pour une actualisation 100 % automatique en ligne, utilisez Google Sheets (voir `Docs/guide_publication.md` et `Automatisation/`).

## 4. Valeurs attendues (données au 04/12/2026, quota 75 M€)

| Indicateur | YTD | N-1 même période |
|---|---|---|
| Opportunités créées | 1 180 (226,5 M€) | 1 049 (201,6 M€) |
| Valeur attendue | 57,4 M€ | 58,8 M€ |
| Taux de réussite | 22,8 % | 31,1 % |
| Cycle de vente moyen | 63 j | 87 j |
| Quota atteint · couverture | 78 % · 3,6× | — |

Les montants changent chaque jour avec la mise à jour : seules les affaires déjà clôturées restent identiques.

## 5. Personnaliser

- **Photo et crédit** : `Images/photo_auteur.png` (même nom dans le .twbx : dossier `Image`), texte « Adapté par » dans l'en-tête.
- **Quota** : paramètre « Quota commercial » dans Tableau et `QUOTA` dans le notebook.
- **Volume ou historique** : `NB_OPPORTUNITES_PAR_AN`, `CROISSANCE`, `ANNEE_DEBUT`, `GRAINE` dans le notebook. Changer la graine ou l'année de début recrée un autre historique.
- **Documentation PDF** : déposez vos captures dans `Ecrans/`, puis lancez `python Docs\construire_documentation.py`. Le script produit le PDF français et le PDF anglais.
