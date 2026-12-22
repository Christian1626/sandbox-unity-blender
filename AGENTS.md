# AGENTS.md — unity-blademaster

## Garder les images pour suivre l'évolution du projet

Toute image produite en travaillant sur le jeu est conservée : captures, planches avant/après, rendus Blender, maquettes, vidéos. Les essais ratés aussi.

- Dossier : `/Users/christian/Documents/repo/unity-blademaster-evolution/` (hors git, trop lourd pour le dépôt).
- Un sous-dossier par étape : `AAAA-MM-JJ_NN_sujet`, où `NN` continue la numérotation existante. Exemple : `2026-12-22_09_ambiance-lune-sol`.
- À la fin de chaque travail visuel, y copier les images. Ne jamais les laisser seulement dans un dossier temporaire (`/private/tmp`, scratchpad) : un redémarrage peut l'effacer.
- Pour un changement visuel, prendre une capture avant et une après, avec le même cadrage.
- Ne jamais écraser ni supprimer une image déjà gardée.

## Tenir à jour la page d'historique

Une page web raconte l'évolution du jeu, étape par étape, avec des avant/après à curseur. Elle doit rester à jour.

- Dossier : `/Users/christian/Documents/repo/unity-blademaster-evolution/historique/` (hors git). `index.html` est la page, `images.py` fabrique ses images et ses vidéos dans `media/`.
- Quand : à chaque changement visible ou sonore validé par l'utilisateur (personnage, animations, VFX, monstres, arène, sons), juste après le commit. Un essai refusé qui a compté y a aussi sa place, avec les étiquettes « Retiré » et « Gardé ».
- Comment :
  1. Ranger les images dans le dossier de l'étape (règle ci-dessus).
  2. Ajouter les couples avant/après dans `images.py`, puis lancer `python3 images.py`.
  3. Ajouter l'étape à la fin de la liste `E` dans `index.html` : date et heure, thèmes, titre, texte court, mesures avant/après, commit.
  4. Ouvrir la page et regarder chaque nouvelle vue en grand, y compris en largeur de téléphone.
  5. Mettre à jour la version en ligne, dont l'adresse est en tête de `images.py`. Garder la même adresse, ne pas créer une nouvelle page. Sans accès à claude.ai, le dire à l'utilisateur.
- N'écrire que des faits vérifiés : mesures réellement prises, vraies images de l'époque. S'il manque un « avant », ne pas en fabriquer un.
- Ne pas supprimer ni réécrire les étapes passées, sauf pour corriger une erreur.
