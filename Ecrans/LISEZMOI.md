# Captures d'écran · Screenshots

Déposez ici vos captures en PNG, avec exactement ces noms. Elles servent aux deux PDF, français et anglais.
*Save your PNG screenshots here with exactly these names. They are used in both PDFs, French and English.*

| Fichier · File | Contenu · Content |
|---|---|
| `00_couverture.png` | facultatif : un montage ou une vue d'ensemble (couverture du PDF) · *optional: montage or overview (PDF cover)* |
| `01_sante_du_pipeline.png` | tableau de bord « Santé du pipeline » · *pipeline health dashboard* |
| `02_commerciaux.png` | tableau de bord « Commerciaux » · *sales reps dashboard* |
| `03_documentation.png` | tableau de bord « Documentation » · *documentation dashboard* |

Conseils · *Tips*:
- Faites les captures depuis Tableau Public une fois le classeur publié : l'affichage y est identique à ce que verront les recruteurs. Sous Windows, utilisez Win + Maj + S.
  *Take the screenshots from Tableau Public once the workbook is published: it shows exactly what recruiters will see. On Windows, use Win + Shift + S.*
- Gardez la même taille pour les trois captures, par exemple le dashboard entier à 1460 × 950 px.
  *Keep the same size for all three screenshots, for example the whole dashboard at 1460 × 950 px.*

Ensuite, depuis le dossier du projet · *Then, from the project folder*:

```bat
python Docs\construire_documentation.py
```

Les PDF `Docs/Documentation_Operations_commerciales_FR.pdf` et `…_EN.pdf` sont régénérés avec vos images. Réutilisez aussi ces captures pour la carte projet de votre portfolio et pour une éventuelle vidéo de démonstration.
*Both PDFs are rebuilt with your images. Reuse these screenshots for your portfolio project card and for a demo video.*
