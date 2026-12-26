# AGENTS.md — unity-blademaster

## Utiliser et nourrir le carnet de savoir-faire

`savoir-faire/` est la mémoire du projet : ce que l'utilisateur a corrigé, et comment chaque élément réussi a été fait (skills, références, sources, scripts). Une correction donnée sur un asset vaut pour les suivants, sans qu'il ait à la redire.

| Travail | À lire |
|---|---|
| tout asset, toujours | `savoir-faire/general.md` |
| personnage, monstre, arme, cheveux, matière | `savoir-faire/modeles.md` |
| marche, course, attaque, réaction | `savoir-faire/animations.md` |
| coup, traînée, impact, particules | `savoir-faire/vfx.md` |
| arme, pas, voix, ambiance sonore | `savoir-faire/sons.md` |
| décor, sol, brume, lumière, couleurs | `savoir-faire/ambiance.md` |
| affichage à l'écran, menu, vie, signes des sorts | `savoir-faire/interface.md` |
| shader, matière, effet, lumière, objet présent en nombre, réglage de rendu | `savoir-faire/performances.md`, en plus du fichier du métier |

1. **Avant** de proposer, créer ou modifier un asset : lire `general.md` et le ou les fichiers du métier. Prendre la recette la plus proche : charger les mêmes skills, repartir des mêmes références et des mêmes scripts. Dire en une ligne quelles règles et quelle recette servent. S'en écarter est permis, en disant pourquoi.
2. **Pendant** : noter les skills, pages, clips, textures et sons vraiment utilisés, avec leur licence.
3. **À chaque correction de l'utilisateur** : écrire la règle tout de suite dans le bon fichier, avec « Vaut pour » et la date, et la citer en une ligne dans la réponse pour qu'il puisse la rectifier. Si elle contredit une règle existante, modifier l'ancienne au lieu d'en ajouter une.
4. **Avant de montrer** : reprendre les règles une par une et corriger ce qui ne passe pas. Si le travail touche au rendu ou aux monstres, lancer aussi le banc de vitesse et comparer au tableau de référence de `savoir-faire/performances.md`.
5. **Après validation** : écrire ou compléter la recette, essais refusés compris, dans le même commit que l'asset.

- Une correction va dans le carnet, pas seulement dans la mémoire privée d'un agent : les autres ne la verraient pas.
- N'écrire que des faits. Un skill ou une page ouverts sans preuve d'usage sont marqués « consulté ».
- Le dépôt est public : pas de nom, pas d'information personnelle, pas d'image tirée d'un jeu.
- Règles courtes. Un fichier de plus de 150 lignes est à élaguer.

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
