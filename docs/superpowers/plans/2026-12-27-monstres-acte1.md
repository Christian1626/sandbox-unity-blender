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
| 6 | `Gardien` | `b5-gardien-enchaine.png` | environ 10,5 m | 150 000 | marche qui traîne ses blocs | fini dans Blender, neuf clips dont cinq sorts, contrôlé le 2026-12-29, verdict de l'utilisateur attendu |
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

**Gardien enchaîné** : voir la section suivante.

## Gardien enchaîné : conception (2026-12-29)

Demande de l'utilisateur : ses animations et 4 ou 5 sorts qui vont bien avec lui, logiques pour un boss beaucoup plus grand que l'orc, inspirés des jeux du même genre. Choix laissés à l'agent directeur. Il passe avant l'Écorce dure et le Singe.

**Idée** : on a enchaîné ce titan à la porte et on lui a scellé des morceaux de mur aux poignets. Ses blocs sont à la fois son arme et son boulet. Tous ses coups viennent de là : il ne lance pas de magie, il tire, traîne, fait tourner et laisse tomber du poids. Le seul moment sans poids est celui où il ouvre sa cage.

### Lecture de la maquette `b5-gardien-enchaine.png`

- Titan momifié, environ 10,5 m, très voûté : la tête est devant les épaules et plus basse qu'elles. Bras très longs. Peau sèche beige-gris tendue sur l'os, tendons en cordes. Côtes ouvertes sur le flanc, lueur cyan dedans.
- Tête dans une cage de fer rivetée en tonneau, pointes en haut et en bas, deux yeux cyan coupés par les barreaux.
- Grosses chaînes croisées sur le dos, les épaules et la taille. Tissu en lambeaux jusqu'aux genoux. Fers aux poignets et aux chevilles. Pieds en racines étalées.
- Deux blocs : morceaux de mur du château (plusieurs pierres, mortier), cerclés de fer riveté, cassés en dessous, plus gros que l'orc.
- Contradiction : de trois quarts, les mains ne se voient pas ; de profil, si. Choix : deux vraies mains, la chaîne part du fer du poignet. Il lui faut ses mains pour ouvrir sa cage.
- Rouille brune et sombre, jamais orangée.

### Règles d'un géant

- **Le poids** : tout prend environ 2,2 fois le temps d'un homme (racine carrée du rapport de taille). Un pas dure 2,4 s ou plus. Le corps part avant le bloc, le bloc arrive après le corps, et il tire le bras en fin de course. Jamais de départ ni d'arrêt sec.
- **La chaîne** : les maillons ne s'étirent pas. Tendue quand elle tire, en courbe quand elle pend, posée au sol quand elle est molle. La longueur en plus pour les coups lointains vient des tours enroulés sur le bras et le dos, qui se déroulent.
- **L'annonce** dure 1,2 à 1,8 s et se lit à deux hauteurs : par la silhouette, et au sol, parce que le joueur collé aux pieds ne voit pas le haut du corps (ombre qui s'étend, gravier qui saute, chaîne qui se tend).
- **La fin d'un coup** : le bloc reste dangereux tant qu'il bouge, puis une ouverture claire de 1,5 à 3 s où il est coincé, déséquilibré ou à terre.
- **Un abri par sort**, toujours différent, qu'on comprend en regardant : près de lui, loin de lui, entre ses jambes, derrière un bloc, par l'ouverture.
- Un impact creuse le sol : dalles cassées et soulevées, vraie profondeur, poussière basse, éclats. Pas de cercle peint au sol.
- Tout se juge avec la caméra du joueur (16° de plongée, 9 m derrière l'orc), à 6 m et à 16 m du boss.

### Clips de base

| Clip | Contenu |
|---|---|
| `Repos` | 8 s, voûté, respiration lente, les blocs traînent au sol et les chaînes se tendent à peine |
| `Marche` | il traîne ses blocs : chaque pas tire un bloc, qui résiste puis racle et laisse un sillon |
| `Attaque` | un bloc levé par-dessus l'épaule et abattu devant lui |
| `Pietinement` | court, pour le joueur collé à ses pieds : il lève un pied, l'écrase, la chaîne de la cheville fouette autour |

### Cinq sorts

| Sort | Geste et effet | Abri | Ouverture |
|---|---|---|---|
| 1. `Moulinet` | Il tourne sur lui-même, les blocs raclent d'abord le sol tout près, puis décollent et s'écartent de 5 à 14 m en trois tours. Pas de tornade : on voit deux blocs, deux chaînes tendues et le sol labouré en spirale. | se coller à lui quand le cercle s'élargit | les blocs retombent, l'élan le fait tomber sur un genou |
| 2. `Fleau` | Il fait tourner un bloc au-dessus de sa tête et le jette à 15 m, droit devant. Le bloc se plante. La chaîne reste tendue à hauteur de poitrine de l'orc, puis il la ramène : elle balaie tout un côté et le bloc revient en creusant une tranchée. | de côté au jet, puis de l'autre côté de la chaîne | entre le jet et le retour, le bloc est coincé |
| 3. `Herse` | Il plante ses deux blocs et tire. Les barreaux de la porte percent les dalles en cercle autour de l'orc, hauts de 4 à 5 m, et se resserrent par à-coups, à chaque traction. | la seule ouverture, un barreau cassé | il est arc-bouté, tête basse, pendant toute la traction |
| 4. `Cage` | Il laisse tomber ses blocs, à droite et à gauche, prend les barreaux de son masque à deux mains et les écarte. Une lumière froide en sort et balaie l'arène comme un phare ; la pierre qu'elle touche blanchit et s'effrite. Les barreaux se referment sur lui. | derrière l'un de ses propres blocs | il est ébloui et cherche ses chaînes à tâtons |
| 5. `Chute` | Il hisse ses deux blocs au-dessus de sa tête, trop lourds, penche en arrière, puis tombe de tout son long. Son ombre grandit sur le sol avant lui. Une onde de dalles soulevées part du corps. | passer entre ses jambes et courir derrière lui | le plus grand : sa tête est enfin à hauteur de l'orc ; il se relève en 3 s |

La cage est le seul rayon : il s'élargit en avançant, ses bords sont déchirés par les barreaux, et il ne ressemble ni au rayon de la Veuve ni à un tube.

### Technique

- 150 000 triangles au plus (un seul boss à l'écran), 220 os au plus, 4 os par sommet. Deux atlas de 4096 permis : corps d'un côté, fer et pierre de l'autre.
- Les effets (dalles, barreaux, poussière, rayon) sont des objets à part, animés par script, avec leurs temps écrits en tête de fichier pour être refaits dans Unity.
- Mesures en plus : longueur de chaque maillon constante, blocs et chaînes contre jambes, corps et sol, place des blocs à chaque impact.

### Caméra de boss (contrôle de l'étape A, 2026-12-29)

Avec la caméra du joueur (16° de plongée, 9 m), on ne voit que les jambes du Gardien, à 6 m comme à 16 m : ni la tête, ni le bloc levé. Le jeu aura besoin d'un cadrage propre au boss. À régler dans Blender pendant l'étape B, puis à refaire dans Unity : caméra plus reculée et plus basse (point de départ : 14 m, 4 à 6° de plongée, visée entre l'orc et la poitrine du boss), l'orc toujours visible et assez grand pour qu'on le dirige. Chaque sort se juge avec ce cadrage ; l'annonce au sol, elle, doit aussi se lire avec la caméra normale.

### Refusé au contrôle de l'étape A

- Peau en écorce de bouleau : presque blanche, avec de longues fentes noires. Une peau momifiée est d'un beige-gris moyen, son relief vient des tendons et des plis, pas de fentes noires.
- Cage en couronne : cylindre ouvert avec de très longues pointes. Elle doit se refermer sur le crâne, sinon on le confond avec le Roi des vaincus.
- Blocs ficelés comme des colis : une grille de fer régulière sur un cube posé droit.
- Pagne en tablier : un seul pan lisse.
- Pas trop courts pour des jambes de 5 m.

### Refusé au contrôle des effets et du `Moulinet` (2026-12-29)

`Moulinet` est accepté : poids, chaînes tendues, chute sur le genou, abri lisible. À corriger dans les effets communs avant les autres sorts :

- Dalles cassées en carton : faces grises et lisses à côté d'un bloc très détaillé, et morceaux presque tous de la même taille. Il faut le grain du sol sur le dessus, une pierre scannée sur la tranche, quelques grandes dalles basculées et beaucoup de petits morceaux.
- Ombre du bloc levé : une ellipse noire et floue se lit comme un trou. Elle doit avoir la forme du bloc, laisser voir les joints, et durcir quand il tombe.
- Bout de chaîne libre au poignet, droit comme un bâton, même après l'arrêt. Il doit onduler puis retomber.
- Pagne en vol : un grand panneau raide. Il faut des lambeaux séparés qui se courbent.
- Étincelles en bâtonnets d'épaisseur constante. Elles doivent s'effiler et varier.
- Le bloc lancé vite ne déplace pas la brume : il doit la déchirer derrière lui.

### Refusé au contrôle de `Fleau` et de `Herse` (2026-12-29)

Les deux sorts sont acceptés, avec ces points à reprendre :

- Coudes repliés à fond quand il lève les blocs (`Herse`, de 1,3 à 2 s) : l'avant-bras se couche sur le bras, et de côté on voit une poutre sciée. Ne jamais fermer un coude ou un genou sous 60°, et le mesurer sur tous les clips. Pour monter une charge plus haut, écarter ou avancer les mains, ou redresser le buste.
- Caméra de boss : près de la moitié de l'image est du ciel vide quand il est penché. Viser plus bas.
- Pour Unity : un barreau passe devant le joueur. Estomper ceux qui sont entre la caméra et lui.

### Contrôle final (2026-12-29)

`Cage` et `Chute` acceptés, ainsi que `Moulinet`, `Fleau` et `Herse` refilmés avec l'orc à 4,89 m/s. Rien n'est renvoyé. Connu et laissé :

- `Cage` : on voit mal le géant environ 0,4 s, vers 7,5 s, quand la lumière passe face à la caméra.
- `Chute` : le masque, les doigts et un genou descendent sous le niveau du sol (67, 48 et 30 cm au plus), dans les creux du dallage cassé. Dans Unity, sans ces creux, ils seraient dans le sol.
- Chaînes de cheville et de flanc : jusqu'à 18 cm dans une jambe (`Chute`), 14 cm (`Moulinet`).
- `Fleau` : la tête et le bras droit se touchent vers 9,1 s.
- Sons et import dans Unity : à faire. Le tableau est à la fin de `blender/monstres_acte1/commun/LISEZMOI.md`.

### Deux étapes, avec un contrôle entre les deux

- **A** : modèle, squelette, `Repos`, `Marche`, `Attaque`, `Pietinement`. Rapport, puis contrôle par la session principale.
- **B** : les cinq sorts avec leurs effets, un par un, chacun livré et commité avant le suivant.

## Rapport attendu

Court : fichiers livrés, commit, triangles et os, mesures (glissement, boucle), sources et licences, écarts restants avec la maquette, étapes sautées, chemins des planches et vidéos à montrer, conseils pour l'agent suivant. Ne rien déclarer validé : l'utilisateur décide.
