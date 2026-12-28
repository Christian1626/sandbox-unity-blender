# Savoir-faire : performances

À lire avant d'écrire ou de modifier un shader, une matière, un effet, un monstre, une lumière ou un réglage de rendu. Lire d'abord [general.md](general.md).

Règle de l'utilisateur : gagner des FPS **sans perte visible**, chaque idée jugée avec un temps mesuré et une différence d'image.

## Valeurs de référence : ne pas faire pire

Vrai build Windows, RX 6950 XT et Ryzen 7 5800X, 2560x1440, le 2026-12-25. « Combat » : l'orc frappe sans arrêt et lance ses huit sorts dans 100 monstres.

| Monstres | Avant (`main`, d2809ad) | Maintenant | 99 % des images sous |
|---|---|---|---|
| 10 | 189 fps | 348 fps | 3,1 ms |
| 50 | 65 fps | 213 fps | 5,0 ms |
| 100, foule serrée | 41 fps | 155 fps | 6,9 ms |
| 100, combat | 77 fps, 49 à-coups de plus de 25 ms en 24 s | 165 fps, aucun | 9,9 ms |

**Avant de livrer** un changement qui touche au rendu ou aux monstres : menu Orc > Livrer Windows > Livrer pour mesurer, puis `Builds/Mesure/unity-blademaster.exe -mesure resultat.txt` (`Mesure.cs`, une minute). Comparer à ce tableau, le mettre à jour s'il s'améliore. Relancer une fois si un pic isolé apparaît : le premier lancement d'un build neuf en a eu un de 122 ms, jamais revu ensuite.

### Au lac noir, avec l'acte 1, et par niveau de qualité

Même machine, le 2026-12-26, avant le bruit en 8 bits (erreur 6 ci-dessous), orc au départ du jeu : le miroir du lac est en vue. Une à trois passes par ligne, écart d'une passe à l'autre jusqu'à 15 % en combat. `-qualite 0` à `3` choisit le niveau.

| Monstres | Avant les options | Très élevé | Élevé | Moyen | Faible |
|---|---|---|---|---|---|
| 10 | 237 à 241 fps | 236 à 245 | 287 à 299 | 329 | 403 |
| 100, foule serrée | 97 à 98 | 95 à 101 | 109 à 112 | 129 | 140 |
| 100, combat | 81 à 92 | 90 à 93 | 98 à 104 | 119 | 121 |

- Avec 100 monstres, sous « Moyen », la carte n'est plus la limite (4 à 5 ms) : c'est le processeur (7 ms). Baisser encore l'image n'y gagne rien.
- « Élevé » avec l'anticrénelage 4× ne gagnait que 5 % : il est en 2×.

## Les six erreurs qui coûtaient le plus

Elles étaient invisibles avec 10 monstres. Les reconnaître dans tout nouvel élément.

1. **Une lumière par monstre, calculée en entier par chaque pixel** (carte 10,6 → 9,5 ms). URP donne à chaque pixel la liste des lumières voisines et fait tout le calcul même pour celles qui n'éclairent rien. Dans `Lune.hlsl`, une lumière hors de portée ou derrière la surface est sautée avant : image identique au pixel près. Reprendre ce test dans tout nouveau shader éclairé.
2. **Éclairer ce qui est caché** (10,6 → 7,0 ms). Dans une foule, dix monstres se cachent les uns les autres. `ProfondeurHorde.cs` dessine d'abord leur profondeur. Tout nouvel objet opaque présent en nombre porte `ProfondeurHorde.Plein` dans son `renderingLayerMask`.
3. **Un objet découpé (`clip`) éclaire toutes ses couches cachées** (31 morceaux de monstres : 9,7 ms → 1,8). Vivant ou jamais découpé : matière pleine (`_ENTIER`). Découpé et présent en nombre : profondeur d'abord, puis couleur sans `clip` et `ZTest Equal` (`_DEVANT`, `Construire.Devant`). Pas encore en feu : matière pleine, échangée au départ du feu (`Ecorce.pleines`), 0,4 ms aux pics du combat.
4. **Un travail lourd par mort, fait d'un bloc** (six découpes de 6 ms dans la même image). `Ecorce.Retarder` et `Achever` : le monstre se fige, la découpe se calcule sur un autre cœur, et chaque image ne dépense que 3 ms. Toute action qui peut toucher dix monstres d'un coup passe par là.
5. **Refaire pour chaque monstre un calcul qui est le même pour tous** (trajet de la lame : 12 ms au début d'un coup). Le calculer une fois, puis le lire (`Orc.Prevoir`).
6. **Une texture lue partout, en 16 bits par canal** (carte : 1,2 ms de moins aux pics du combat, 0,2 hors combat). `Bruit.asset` est lu par presque tous les shaders, jusqu'à des dizaines de fois par pixel, et les cartes AMD filtrent ce format bien plus lentement. En 8 bits signés (`Construire.Bruit`), l'œil ne voit rien : aucune valeur ne bouge de plus d'un demi-pas. Toute texture de calcul commence en 8 bits ; 16 seulement si un défaut se voit.

## À-coups : tout ce qui se dessine passe par les images de lancement

Mesuré le 2026-12-26 sur M4 Pro, vrai build sans fenêtre, 2560x1440, 10 monstres, machine calme. La première fois qu'une matière apparaît, la carte fabrique son programme : 160 à 830 ms d'image figée. Le système garde le résultat, donc seule la **première** traversée après un build neuf saccade. Rien de tel n'a été mesuré sur Windows.

| Cache vide, une traversée de l'acte 1 | Avant | Après |
|---|---|---|
| Images du jeu de plus de 60 ms | 35 (9,4 s perdues, pire 830 ms) | 0 sur deux traversées (pire 36 ms) |
| Premier lancement, jusqu'à la 6e image | 20,4 s | 26,9 s |
| Lancements suivants | 4,0 s, dont une image de 1,2 s | 1,9 s |

- L'écran de chargement couvre ce travail, découpé en 65 étapes (`Orc.Etapes`), une par image : au premier lancement, la plus longue dure 1,6 s, au lieu de 4,3 s avec 43 étapes. Le jeu est arrêté pendant ce temps (`Chargement.Geler`). Étape ajoutée ou retirée : mettre `PAS` à jour, l'éditeur le rappelle. Traversée refaite ensuite, cache vide : toujours 0 image de plus de 60 ms, pire 35 ms.
- `Orc.Start` dessine une fois un exemplaire de tout. **Un nouvel élément s'y ajoute** : les objets posés de l'acte 1 y sont d'office (`Acte1.Preparer`) ; ce qui est dessiné par instances, par particules ou créé en jeu, non.
- Cette petite image a le **format de l'écran** (`RGB111110Float`). Dans un autre format, tout est refabriqué en jeu.
- **Aucune lumière principale à zéro** : sans elle, URP change le programme de tout ce qui est en vue (une image de 8,3 s, forcée, sur cache vide). D'où le plancher dans `Arene.Eclairer`.
- Mis hors de cause au deuxième passage : ramasse-miettes, réveil des lieux, naissance et découpe des monstres.
- Fabriquer les programmes en parallèle (`GraphicsStateCollection.WarmUp`) : pas de gain vu sur Mac, un seul service du système compile.
- Trouver ce qui manque : build de développement, cache vide, `GraphicsStateCollection.BeginTrace`, puis lire ce qui s'ajoute après le lancement.

Acte 1, 10 monstres : médiane 12,2 à 12,6 ms, 99 % sous 27 ms (ancienne arène : 10,9 et 26). Lieux : 11,8 (Porte) à 13,5 (Gorge, Allée). Avec 100 monstres : 17,8 et 37 ms (arène : 21,0 et 42). Rivière de ramures : 0,13 ms. Retouches du 2026-12-27 (eau simulée, Éclat, pont), même build avant et après, chaque image attendue, donc plus lente qu'en jeu : lac 10 monstres 15,4 à 16,0 ms → 15,9 à 16,1 ; cendre 18,9 → 19,3, à 100 monstres 34,3 → 36,2 ; pont 20,8 → 21,3, à 100 monstres 38,4 → 40,0 (un seul couple propre).

## À vérifier avant de livrer

1. **Un effet transparent sort du shader avant ses calculs chers** là où le résultat est nul de toute façon : `[branch] if (…) return 0.;` avant le bruit. La borne se calcule avec le pire du bruit, et se vérifie avec une borne volontairement fausse, qui doit se voir.
2. **Compter les couches.** Vingt disques transparents presque vides posés l'un sur l'autre coûtent vingt fois l'écran.
3. **Mesurer au pire moment** : foule serrée après 5 s de mêlée, combat, pic du coup 3 (V vers 70). Des monstres répartis ou figés cachaient les plus gros défauts : 105 fps en éditeur, 41 en foule serrée.
4. **Mesurer chaque retouche seule** et retirer celles qui ne gagnent rien : elles compliquent le code.
5. **Pas de boucle sur tous les monstres dans un pixel.** Effet court (ombre au pied, creux dans la brume) : la grille `_HordeCases` (`Ecorce.Brumer`), 12 monstres par case, les plus proches d'abord. Effet à longue portée (lueur) : ne pas le couper au loin, cent petites lueurs s'additionnent et se voient. Le séparer en deux, dont la somme est exacte : près de la source à chaque pixel, le reste dans une petite table calculée une fois par image (`Brume.shader`, passe « Lueurs »).
6. **Boucle « chacun regarde tous les autres »** : ne pas lire `transform.position`, chaque lecture appelle Unity. Garder la position dans un champ (`Ecorce.ici`). Pas de `FindAll` par image.
7. **Animations calculées à la main : un seul `PlayableGraph` pour le groupe** (`Ecorce.Animer`, appelé par `Arene.Update`). Lire la pose avant cet instant donne celle de l'image d'avant : appeler `Animer` d'abord, comme `Cuire`.
8. **Une passe plein écran sans rien à faire ne se dessine pas** (`ChocEcran`). Pas de `FullScreenPassRendererFeature` avec « Fetch Color Buffer » : il copie toute l'image à chaque fois.
9. **Un morceau n'a pas plus de triangles que le corps n'en avait à l'écran** (`Ecorce.Detail`).

## Comment font les gros jeux, et nous

| Pratique | Source | Chez nous |
|---|---|---|
| Limiter les shaders « forward » éclairés par plusieurs lumières ; un essai à 16 lumières montrait un écart « énorme » | [Last Epoch](https://forum.lastepoch.com/t/performance-optimization-coming-in-convergence/52263), même genre, fait avec Unity | erreur 1 |
| Réduire les couches transparentes : un combat de boss est passé d'environ 45 à 100 fps | même page | à surveiller pour chaque sort |
| Réserver les effets d'avance au lieu de les créer en plein combat | même page | déjà fait (`Effet.Lancer`, `Decoupe.Chauffer`) |
| Ne modéliser que ce que voit une caméra vue de haut | [Diablo III, GDC 2012](https://www.4gamer.net/games/008/G000817/20120309086/) | non : 36 000 triangles par monstre, 490 000 pour l'orc |
| Animer moins souvent ce qui est loin : 15 fois par seconde ou moins | [Unreal](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-optimization-in-unreal-engine) | pas fait, pas nécessaire à 100 |
| Pour des centaines ou des milliers de figurants : animation dans une texture et dessin groupé | [Unity](https://unity.com/en/blog/rendering-at-scale-efficient-strategies-for-massive-object-counts) | pas fait ; à envisager au-delà de 200 monstres |

Aucun chiffre public trouvé pour Lost Ark ni Diablo IV : ne pas en citer.

## Mesuré, gardé avant le 2026-12-25 (M4 Pro, 3024x1898)

| Défaut | Correction | Avant | Après |
|---|---|---|---|
| Écorcés vivants avec le `clip` de la brûlure (50 monstres) | `MAT_Ecorce_Vif` ; racines et crânes du sol aussi | 36,0 ms | 18,6 ms |
| Onde du coup 3 : bruit calculé sur tout le disque, même vide | sortie anticipée de `_G_ONDE` et des bouffées dans `FX.shader` | 36,2 ms | 27,7 ms |
| Brume à la taille de l'écran | plafonnée à 540 lignes | 31,9 ms | 20,2 ms |

Rien du 2026-12-25 n'a été mesuré sur Mac. La profondeur d'abord y est coupée pour les vivants : les cartes Apple écartent déjà ce qui est caché.

## Essayé, sans gain ou refusé : ne pas refaire

Sur RX 6950 XT :
- **Alléger la géométrie n'est pas la clé.** Déformer 100 monstres de 51 000 sommets : 0,4 ms. Niveaux de détail automatiques pour l'orc : 0,1 à 0,2 ms, et des trous dans le tissu. Niveaux plus agressifs pour les monstres : 0,7 à 1,2 ms, mais les crânes se percent.
- Brume éclairée un pas sur deux, ombre de la brume sans les monstres, lumière sautée si elle paraît négligeable : 0,1 à 0,2 ms, et l'image change (jusqu'à 45 niveaux sur 255).
- Sans gain net : ombres en 2048, bloom en qualité normale, texture opaque coupée, particules cachées, boucles des flaques de `Sol.shader`. Avec perte visible : MSAA coupé (0,9 ms), ombres coupées (0,6 ms).
- Bruit de la brûlure à 2 octaves dans l'ombre des morceaux : 0,1 ms avec le bruit 16 bits, rien avec le bruit 8 bits. Retiré.
- Brume : profondeur recopiée en petit pour le lissage et la pose (0,04 ms, contours changés) ; lumière sautée au-delà de 42 m (0,01) ; ombre propre sans les monstres (0,04).
- Filtrage anisotrope coupé (0,15 ms, sol flou de loin), menu replié, yeux cachés (0,05 ou moins).
- Eau simulée (`Ondes.cs`, 768 × 768, 60 pas par seconde) au lieu d'anneaux calculés par pixel et par monstre, sur M4 Pro en 3024 × 1890 : sol du lac −0,25 ms à 10 monstres et −0,58 à 100, simulation +0,07 à 0,16 ms par image, processeur +0,08 à 0,3 ms (dans l'éditeur).
- Rendu allégé (touche F) : pas de gain net en foule, 1,3 ms de moins au pic du coup 3.

Sur M4 Pro, sans gain : MSAA 2 ou 1, texture opaque coupée, bloom en qualité normale, ombres douces moins fines, passe Choc sautée, tri des monstres par rayon, bruit 8 bits, sortie anticipée de la colonne et de la couronne. `Cull Back` sur l'Écorcé : des lamelles disparaissent.

## Pistes, pas faites

- **IL2CPP** (C# compilé en natif) : le module n'est pas installé dans cet éditeur, les builds sont en Mono. Gain non mesuré, peu utile ici : à 100 monstres, processeur 4,4 ms, carte 5,9.
- **Vrais modèles allégés de l'Écorcé** faits dans Blender (environ 10 000 triangles, relief dans la texture) à la place des niveaux automatiques : environ 1 ms en foule serrée d'après l'essai en LOD 3.
- **Brume, 0,3 ms de plus hors combat, image très proche mais pas identique** : 432 lignes au lieu de 540 (0,25 à 0,30 ms, contours un peu changés), ou moins de pas sur les rayons courts, `22 * sqrt(longueur / 35 m)` (0,15 ms). Rien ne se voit sur une image fixe ; le mouvement n'a pas été jugé.
- **Morceaux en feu** : 1,3 ms aux pics avant le bruit 8 bits.
- **Lumières des effets** : une trentaine allumées en même temps dans une grosse mêlée, d'une portée de 14 à 18 m, coûtent 1,9 ms sur 9,5. Elles éclairent tout l'écran, donc le test de portée n'y change rien. En allumer moins (une par groupe de gerbes) changerait l'image : à proposer d'abord. En couper une sur deux : 0,7 ms aux pics.
- Rayon de la Veuve (`Ecorce.Fendre`) : trois découpes encore faites sur le fil principal, une par image.
- **Hors combat, 10 monstres (2,9 ms avant le bruit 8 bits), un élément coupé à la fois** : brume 0,95, orc 0,42 dont cheveux 0,20, MSAA 0,41, monstres 0,28, leurs lueurs 0,26, ombres 0,25, ciel 0,18, post-traitement 0,17, sol 0,14, le reste sous 0,1. Rien d'autre que la brume ne domine.
- Reste de l'image à 100 monstres (6,1 ms) : monstres 1,8, brume 1,3, ombres 0,8, orc 0,5, sol 0,4. Sur M4 Pro seulement : ombres en 2048, 0,8 à 2,6 ms de moins ; brume à 400 lignes, environ 1 ms.

## Selon la carte graphique

| | Apple | AMD | NVIDIA |
|---|---|---|---|
| Agrandissement sans autre changement (touche F, échelle 0,77) | MetalFX Spatial | FSR 1 | FSR 1 |
| Agrandissement temporel livré avec Unity | MetalFX Temporal | FSR 2 ; FSR 3 et 4 en Direct3D 12 seulement | DLSS 4 |

- **Windows reste en Direct3D 11** : Direct3D 12 a fait perdre la carte à l'entrée en jeu sur une RX 6950 XT (commit `575e119`).
- **Agrandissement temporel** (FSR 2 et plus, DLSS, STP) : URP 17.7 ne l'active que MSAA coupé, et ne donne la vitesse des pixels que pour les objets opaques. Nos effets sont transparents : risque de traînées fantômes. Pas essayé.
- **Une passe qui change `_ScreenParams` la rend à la taille de l'écran** (`camera.pixelWidth`), pas à celle de l'image réduite : FSR la lit. `Reflet.cs` se trompait, et la touche F ne montrait qu'un coin de l'image au lac. Corrigé le 2026-12-26.
- **Changer d'agrandisseur en jeu** : `SetUpscaler(id)` sur le pipeline en cours. Changer seulement l'asset laisse le bilinéaire, sans message.
- Le « Depth Priming » d'URP est refusé tant que le MSAA est actif : c'est pourquoi `ProfondeurHorde` existe.

## Mesurer sans se tromper

- **Tester chaque hypothèse avant de corriger.** Le 2026-12-25, deux évidences étaient fausses : les 5 millions de sommets et les triangles de l'orc. Couper un élément, lire le temps, le remettre. Vérifier qu'il est vraiment coupé : `Effet` rallume ses lumières à chaque image, le premier essai ne mesurait rien.
- **Mesurer dans un build.** L'éditeur ajoute environ 3 ms par image et cache la vraie limite : hors combat, 246 fps dans une vue de 1469x732, quand le build en fait 348 en 2560x1440. Regarder aussi les pires images, pas seulement la moyenne : ce sont elles qui se sentent. **Lancé avec `-batchmode`, le build n'appelle jamais les caméras** : 2000 fps annoncés sans rien dessiner. Appeler `cam.Render()` à chaque image, attendre la carte (lire un pixel) et garder une photo de chaque mesure : c'est elle qui a montré que l'orc était resté au lac. Déplacer l'orc après l'écran de chargement, pas avant. Un rendu Blender en parallèle fausse tout (5 fps au lieu de 60).
- **Essayer sans toucher au projet** : copier `Builds/Mesure` ailleurs, y ajouter des chronomètres ou des interrupteurs en recompilant `Assembly-CSharp.dll` avec le `csc.dll` de l'éditeur, contre les DLL du build. Cinq secondes par essai. Dans le combat, changer de variante toutes les 5 images et comparer aux témoins juste avant et juste après : bruit de 0,1 ms au lieu de 0,7.
- Repères du profileur, laissés dans le jeu : `Ecorce.Animer`, `Brumer`, `Cuire`, `Achever`, `Attendre`, `Decoupe.Lire`, `Calculer`, `Faire`, `Orc.Prevoir`. En ajouter un à tout calcul de plus de 0,5 ms.
- `FrameTimingManager` donne le temps de la carte et du processeur séparément (pas de la carte sur Mac). Celui de la carte est stable à 2 %. Écarter le premier passage après une réimportation.
- Comparer deux rendus dans la **même image figée**, `dithering` de la caméra coupé, avec un témoin qui ne change rien et un cas volontairement faux qui doit se voir. Refaire le test en foule serrée. Pour figer un combat : `Time.timeScale = 0`.
- Prouver qu'un changement de code ne change rien au jeu : `Time.captureDeltaTime = 1/60`, `Random.InitState`, puis comparer positions et os sur 10 s. À pas fixe, deux parties sont identiques au bit près.
- `Essai.Lancer` remplit la console de « JobTempAlloc » : ses centaines d'images d'un coup en sont la cause. Instants à photographier : numéros d'image pour les sorts, valeur de V pour les coups.
- Geler un coup : `Ecorce.fige = true` d'abord, sinon un monstre qui touche l'orc casse le combo.
- Pause et options : menu Orc > Livrer Windows > Livrer pour essayer, puis `Builds/Essai/unity-blademaster.exe -options dossier` (`EssaiOptions.cs`, une minute). Souris et clavier virtuels, 65 vérifications, chaque niveau photographié sur la même image arrêtée. `-pauses 180` ne fait que des pauses.
- Un build ou un `SaveAssets` retouche `ProjectSettings`, `GraphicsSettings`, `PC_RPAsset` et des matières : relire `git status` et remettre ce qui n'est pas voulu.
- Skills utilisés : `analyze-profiler-captures` (consulté), `systematic-debugging`.
