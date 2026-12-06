# Publier gratuitement : dashboard, documents, vidéo et portfolio

*English version: [publishing_guide.md](publishing_guide.md)*

| Quoi | Où (gratuit) | Pourquoi |
|---|---|---|
| Dashboard interactif | **Tableau Public** | seul hébergeur gratuit des classeurs Tableau, consultable sans compte |
| Code, notebook, données, docs | **GitHub** (dépôt public) | prouve votre méthode ; les recruteurs data y regardent |
| Vidéo de démonstration | **YouTube** en « non répertoriée » (ou Vimeo) | streaming adapté au mobile, sans consommer la bande passante de votre site |
| PDF de documentation | votre site (dossier `docs/`) ou GitHub | fichiers légers, téléchargeables |
| Portfolio | **Netlify** (votre site actuel) | il relie le tout |

## 1. Tableau Public
1. Ouvrez le classeur dans **Tableau Desktop Public Edition** (la Free Edition ne publie pas).
2. *Serveur > Tableau Public > Enregistrer sur Tableau Public*, puis titre : « Opérations commerciales GTM (FR) ».
3. Sur la page publiée, ouvrez **Paramètres** : ajoutez la description (`Portfolio/description_projet.md`, ou `Portfolio/project_description_EN.md` en anglais) et autorisez le téléchargement si vous le souhaitez.
4. Cliquez sur **Partager** et copiez le lien. Il servira pour le bouton « Voir le dashboard » et le code d'intégration.

Pour mettre la version en ligne à jour, refaites l'étape 2 : la publication remplace la version précédente.

## 2. GitHub
1. Créez un dépôt public `operations-commerciales-tableau`.
2. Poussez le dossier du projet. Le `.gitignore` exclut le journal, les sauvegardes et la clé Google.
3. GitHub refuse les fichiers de plus de 100 Mo. Le `.twbx` (≈ 4 Mo) et l'Excel passent sans problème. Pour un fichier plus lourd (vidéo, ancien .pbix), utilisez une **Release** : onglet *Releases > Draft a new release*, puis glissez le fichier en pièce jointe.
4. GitHub affiche automatiquement `README.md` (anglais) en page d'accueil. Il renvoie vers `LISEZMOI.md` (français), et inversement.

## 3. Vidéo
- Enregistrez 60 à 90 s : le problème métier, une page, un filtre, un insight. Sous Windows, utilisez Win + Alt + R (Xbox Game Bar) ou l'outil Capture.
- Mettez-la sur YouTube en **non répertoriée**, puis intégrez-la :
  ```html
  <iframe src="https://www.youtube-nocookie.com/embed/ID_VIDEO" title="Démo Opérations commerciales"
          loading="lazy" allowfullscreen style="width:100%;aspect-ratio:16/9;border:0"></iframe>
  ```
- Évitez de placer un MP4 directement sur Netlify : sur l'offre gratuite, chaque Go envoyé aux visiteurs consomme des crédits, et le site est mis en pause quand ils sont épuisés.
- Pour un aperçu silencieux sur la carte projet, un GIF ou un WebM court (< 3 Mo) suffit.

## 4. Portfolio Netlify
1. Ajoutez la carte et, si vous le voulez, le dashboard intégré : `Portfolio/integration_portfolio.html`.
2. Copiez les PDF (`Documentation_Operations_commerciales_FR.pdf` et `…_EN.pdf`) dans `docs/` de votre site et les captures dans `images/`.
3. Gardez des images légères (WebP, ≤ 300 Ko) et regroupez vos modifications en un seul déploiement : sur l'offre gratuite actuelle, chaque mise en production consomme aussi des crédits.

## 5. Option : actualisation 100 % automatique en ligne (Google Sheets)
Tableau Public ne relit qu'une seule source sans republier : Google Sheets, une fois par jour.
1. Créez un Google Sheets vide. Dans Google Cloud, créez un **compte de service**, activez l'API Google Sheets et téléchargez la clé JSON. Ne la publiez jamais : elle est exclue par le `.gitignore`.
2. Partagez le Google Sheets avec l'e-mail du compte de service, avec le droit Éditeur.
3. Dans le notebook, renseignez `GOOGLE_SHEET_ID` et `CLE_COMPTE_SERVICE`, puis lancez-le une fois.
4. Dans Tableau :
   - créez une source Google Drive vers ce classeur, avec les mêmes relations : Pipeline ↔ Activities sur `Opportunity_ID`, Pipeline ↔ Appraisal sur `Sales_Rep` ;
   - faites *Données > Remplacer la source de données* pour chacune des deux sources (Pipeline et Funnel) ;
   - publiez en cochant **« Maintenir mes données synchronisées »**.
5. Pour que les données avancent sans votre PC, `Automatisation/actualisation_quotidienne.yml` lance le notebook chaque jour sur GitHub Actions.
