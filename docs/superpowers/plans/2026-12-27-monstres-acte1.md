# Monstres de l'acte 1 : contrat commun des agents

Date : 2026-12-27. Statut : en cours. Spec : `docs/superpowers/specs/2026-12-26-monstres-acte1.md`.

## Ce que l'utilisateur a demandé

- Modéliser les monstres choisis, **au plus près de la maquette et de la direction artistique du jeu**. Chercher des textures de référence sur internet si besoin.
- Squelette, animation de **marche ou course**, animation d'**attaque**.
- Pour les deux boss (Roi des vaincus, Gardien enchaîné) : **3 ou 4 sorts amusants** qui vont bien au personnage, inspirés de Khazan, Sekiro, Elden Ring, WoW, Diablo.
- **Un monstre à la fois, un agent par monstre**, pour ne pas surcharger la machine.
- Partir de la branche de l'acte 1.

- **Blender seulement** : modèles et animations. « Tu n'as pas besoin de Unity » (2026-12-27).

Hors périmètre, à ne pas faire : Unity (import, matière, préfabriqué, captures), intelligence des monstres, placement dans l'acte, points de vie, sons, choix du boss de l'acte.

## Ordre et suivi

| N° | Nom de fichier | Maquette | Taille debout, à l'échelle de la maquette | Triangles au plus | Déplacement | Statut |
|---|---|---|---|---|---|---|
| 1 | `Rodeur` | `m1-rodeur.png` | 1,0 m au garrot | 36 000 | course de prédateur, et marche | fait, à valider |
| 2 | `Noye` | `m2-noye.png` | 2,6 m sans les bois | 36 000 | marche lourde, qui traîne | fait, à valider |
| 3 | `Vaincu` | `m3-vaincu.png` | 2,3 m sans les racines | 40 000 | marche derrière le bouclier | fait, à valider |
| 4 | `EcorceDure` | `m4-ecorce-dure.png` | 3,0 m | 45 000 | marche sur les poings | à faire |
| 5 | `Singe` | `r5-singe-couronne.png` | environ 7 m, selon le rocher de `Acte1.Eclat` | 100 000 | marche sur les poings, plus le réveil du rocher | à faire |
| 6 | `Gardien` | `b5-gardien-enchaine.png` | environ 10,5 m | 130 000 | marche qui traîne ses blocs | à faire |
| 7 | `Roi` | `b4-roi-des-vaincus.png` | environ 10,5 m | 130 000 | marche lente | à faire |

L'orc mesure 2,18 m debout. Un gardien environ cinq fois plus grand que l'orc est une proportion acceptée (`2026-12-25-demesure-design.md`).

## Où ranger

- **Dépôt** : worktree `.claude/worktrees/acte1-monstres`, branche `acte1-monstres`. Ne toucher à aucun autre worktree. Commits locaux, jamais de `git push`, jamais de `git stash`.
- **Sources Blender** : `<dépôts>/blender/monstres_acte1/<nom>/` (hors git), avec `scripts/`, `ref/` (textures et `SOURCES.md`), `travail/`, `rendus/`. Les outils communs vont dans `monstres_acte1/commun/`. Recopier `scripts/` et `commun/` dans `blender/monstres_acte1/` du worktree avant le commit, sans les `.blend` ni les textures sources.
- **Unity** : rien pour l'instant. Aucun fichier dans `Assets/`.
- **Images et vidéos** : `<dépôts>/unity-blademaster-evolution/2026-12-27_70_monstres-acte1/<nom>/`. Tout y va, essais ratés compris, sans jamais écraser un fichier.

## Déroulé pour un monstre

1. **Lire** `savoir-faire/general.md`, `modeles.md`, `animations.md`, `performances.md` (et `vfx.md` pour les boss), puis charger les skills `creature-artist`, `rigging`, `animation`. Ouvrir la maquette en grand et la recadrer : face, profil, tête.
2. **Fiche** : relever sur la maquette proportions, nombre de pièces, couleurs mesurées, et les contradictions entre les vues. Chercher des références de matières et de mouvement (animaux, vidéos, mocap). Textures en CC0 seulement (Poly Haven, ambientCG), source et licence notées.
3. **Modèle** par script, dans la lignée de l'Écorcé : `blender/ecorce_concept/v2/scripts/` (`modele.py`, `rig.py`, `jeu.py`). Au moins **trois passes** de comparaison, rendu à côté de la maquette au même cadrage, écarts listés puis corrigés : silhouette d'abord, puis masses, puis détails et matières.
4. **Squelette et clips** à 60 images/s : `Repos`, `Marche` et/ou `Course`, `Attaque` (et ce qu'ajoute la section du monstre). Quatre os par sommet au plus.
5. **Maille de jeu** : allégée au budget, atlas, cuisson couleur, normale et masque, fichier `.blend` final prêt à exporter. Pas d'export FBX à livrer.
6. **Rendus dans Blender** : à côté de l'orc (`blender/orc_blademaster_opus_unity`), lumière de lune et brume du jeu (`ecorce_concept/v2/scripts/decor.py`), dont une vue de la caméra du jeu (dans le dos de l'orc, 16° de plongée, 9 m), au repos, en marche et à l'attaque.
7. **Contrôle** : regarder soi-même chaque animation en grandes images à intervalles réguliers ; mesurer glissement des pieds, écart de boucle, enfoncement dans le sol, faces retournées, pièces qui se traversent.
8. **Livrer** : planche maquette contre rendu, vidéos des clips, commit, rapport.

## Règles de direction artistique

- Yeux cyan qui luisent au fond des orbites pour tous. Cyan aux yeux et au cœur seulement. **Ni feu, ni orangé, ni rouge** : réservés à la lame de l'orc.
- Fantasy 3D stylisé, proportions crédibles, matières détaillées, ni cartoon ni photo. L'orc et l'Écorcé sont l'étalon.
- La silhouette se lit dans la brume, à contre-jour. Le Noyé ne doit pas se confondre avec l'Écorcé.
- Une attaque s'annonce : le joueur voit venir le coup (environ 0,8 s pour un monstre), et le cœur s'emballe pendant qu'il arme.
- Pas d'arrêt sur image, pas de pose tenue sans vie.

## Refusé au contrôle du Rôdeur, à éviter dès la première passe

- Grandes plaques d'os lisses et pâles, comme des feuilles de papier : des pièces petites, épaisses, à arêtes franches, fendues, à moitié prises sous l'écorce.
- Éclats de bois en triangles plats et propres : des brins épais, serrés, effilochés au bout, avec la fibre dans la longueur.
- Zone vide derrière la tête : nuque et gorge entourées de matière.
- Œil à facettes dans une orbite d'un vert uni : contour rond, fond sombre, lueur qui part de la pupille et décroît sur l'os.
- Cœur d'un vert égal partout : presque blanc au centre, sombre au bord.
- Os de membre qui se retourne en une image : `mesures.py` le refuse maintenant (seuil 60°). Regarder aussi quelques suites d'images consécutives, pas seulement des planches espacées.

## Refusé au contrôle du Noyé

- Membre en caisson : colonne droite à arêtes, coupée net à l'articulation. Un membre coule d'une pièce à l'autre, sa section est irrégulière, son contour est une courbe.
- Corps trop noir et trop uniforme : mesurer les couleurs de la maquette zone par zone, et comparer en chiffres.
- Orbite, narine ou trou bordés d'un anneau parfait, comme un hublot : bord irrégulier, taillé dans la matière.

## Refusé au contrôle du Vaincu

- Taille en boîte : bord horizontal droit en haut des plaques, vide noir sous les côtes. Le ventre est plein, les racines débordent sur l'armure. Vérifier que le tri des pièces cachées (`elaguer`) n'a pas jeté l'intérieur du corps.
- Jambes lisses et droites, comme un pantalon : nœuds, échardes et radicelles qui cassent le contour dès la première passe.
- Tissu trop court et trop étroit : mesurer sa longueur et sa largeur sur la maquette.
- Arme trop fine : son fer doit se voir de la caméra du jeu pendant l'annonce, son plat tourné vers elle.
- Couleurs trop grises : les juger après cuisson, dans la lumière de la maquette et dans celle du jeu.

## Machine et lancements

- **Une seule tâche lourde à la fois** (rendu, cuisson). D'autres sessions utilisent la machine : avant chaque lancement, regarder si un autre Blender ou Unity tourne ; attendre qu'il ait fini, sans jamais l'arrêter.
- Blender sans fenêtre (`/Applications/Blender.app/Contents/MacOS/Blender -b`), jamais de fenêtre visible. Ne pas lancer Unity.
- **Des commandes courtes.** Un script de contrôle ou de mesure finit en une minute environ, sauf si une mesure plus longue est nécessaire pour être fiable. Aperçus en basse définition et peu d'échantillons, pleine qualité à la fin seulement. Les petits contrôles indépendants (mesures sur un fichier, recadrages, planches) se lancent ensemble dans un même appel. Garder tous les contrôles prévus, même les lents.
- Avant de supprimer un fichier qu'on n'a pas créé, regarder ce qu'il contient, et ne pas le supprimer si c'est le travail de quelqu'un d'autre.
- Pas de `cd` avant un `rm`, pas de `*` dans un `rm` : toujours le chemin complet, écrit en toutes lettres. Sinon Claude Code affiche « Dangerous rm operation » et attend l'utilisateur. Pour des images temporaires, prendre un dossier neuf au lieu de vider l'ancien.
- Tenir `travail/ETAT.md` à jour à chaque étape, et copier les essais dans le dossier d'images au fur et à mesure : un dossier temporaire peut disparaître avec un redémarrage.
- Une commande qui ne répond pas, même courte : l'arrêter, le dire à la session principale, ne pas en empiler d'autres.
- Pas de scan du disque entier, pas de `find /`.
- Le dépôt est public : aucun nom, aucun chemin personnel, aucune image tirée d'un jeu.

## Sorts des boss

Règles : le sort s'annonce par le geste, l'effet touche ce qu'il montre, un effet au sol creuse le sol, plusieurs couches, jamais de feu. Matières : acier, racines, pierre, brume, lumière froide. Chaque sort a son clip et son effet, animés et rendus dans Blender.

**Roi des vaincus**
1. *Pluie de lances* : il arrache les lances de son dos et les jette au ciel ; leurs ombres marquent le sol, elles retombent en cercle et restent plantées.
2. *Levée des vaincus* : il plante l'épée, des bras de soldats et des racines sortent du sol en vagues qui avancent.
3. *Lame reforgée* : les débris d'armes du champ de bataille volent vers l'épée brisée et la complètent ; trois grands coups, puis elle éclate.
4. *Chute du roi* : il se dissout dans la brume, sa cape retombe vide, puis il tombe du ciel, épée en avant.

**Gardien enchaîné**
1. *Moulinet* : ses deux blocs tournent de plus en plus large ; on est à l'abri tout près de lui.
2. *Fléau* : un bloc écrase le sol au loin, la chaîne reste tendue, puis il la ramène et balaie tout le passage.
3. *Herse* : il tire sur ses chaînes, les barreaux de la porte sortent du sol en cercle autour de l'orc et se resserrent, avec une seule ouverture.
4. *Cage ouverte* : il écarte les barreaux de son masque, la lumière froide balaie l'arène ; on s'abrite derrière ses propres blocs.

## Rapport attendu

Court : fichiers livrés, commit, triangles et os, mesures (glissement, boucle), sources et licences, écarts restants avec la maquette, étapes sautées, chemins des planches et vidéos à montrer, conseils pour l'agent suivant. Ne rien déclarer validé : l'utilisateur décide.
