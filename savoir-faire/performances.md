# Savoir-faire : performances

À lire avant d'écrire ou de modifier un shader, une matière, un effet, un monstre ou un réglage de rendu. Lire d'abord [general.md](general.md).

Au repos et jusqu'à 50 monstres, le jeu est limité par la carte graphique. Dans une vraie mêlée de 100 monstres sur PC, c'était le processeur (11,4 ms contre 9,4) : regarder les deux avant de choisir quoi corriger. Règle de l'utilisateur : gagner des FPS **sans perte visible**, chaque idée jugée avec un temps mesuré et une différence d'image.

## À vérifier avant de livrer

1. **Pas de `clip` ni de `discard` sur un objet qui n'est pas découpé en ce moment.** Même quand il ne coupe rien, la carte ne sait plus ce qui est caché derrière : elle éclaire toutes les couches. Si l'objet n'est découpé qu'à sa mort, deux matières : pleine tant qu'il vit, découpée ensuite. Dans `Solide.shader` : mot-clé `_ENTIER`, file 2000 (`Construire.Entier`).
2. **Un effet transparent sort du shader avant ses calculs chers** là où le résultat est nul de toute façon : pas encore né, fini, hors du front de l'onde. `[branch] if (…) return 0.;` avant le bruit. La borne se calcule avec le pire du bruit, et se vérifie avec une borne volontairement fausse, qui doit se voir.
3. **Compter les couches.** Vingt disques transparents presque vides posés l'un sur l'autre coûtent vingt fois l'écran. Un quad à peine plus grand que ce qu'il montre.
4. **Mesurer au pire moment, pas au repos** : pic du coup 3 (V vers 70), puis 50 et 100 monstres. Le repos cachait les deux plus gros défauts.
5. **Mesurer chaque retouche seule** et retirer celles qui ne gagnent rien : elles compliquent le code.
6. **Nouvelle matière d'un objet présent en nombre** (monstre, débris, décor) : la regarder à 50 exemplaires avant de la valider.
7. **Pas de boucle sur tous les monstres dans un pixel**, encore moins à chaque pas d'une marche de rayon. Effet court (ombre au pied, creux dans la brume) : lire la grille `_HordeCases` (`Ecorce.Brumer`), 12 monstres par case, les plus proches d'abord. Effet à longue portée (lueur) : ne pas le couper au loin, cent petites lueurs s'additionnent et se voient. Le séparer en deux, dont la somme est exacte : `Vive - Douce` près de la source, `Douce` dans une petite table calculée une fois par image (`Brume.shader`, passe « Lueurs »).
8. **Dans une boucle « chacun regarde tous les autres », ne pas lire `transform.position`** : chaque lecture appelle Unity. Garder la position dans un champ (`Ecorce.ici`), mis à jour à chaque déplacement. Pas de `FindAll` par image : il crée des déchets en mémoire.
9. **Animations calculées à la main : un seul `PlayableGraph` pour tout le groupe**, évalué une fois par image (`Ecorce.Animer`, appelé par `Arene.Update`). Un graphe par monstre fait attendre le processeur à chaque monstre. Toute retouche d'os (`Secouer`) vient après, et lire la pose avant cet instant donne celle de l'image d'avant : appeler `Animer` d'abord, comme `Cuire`.
10. **Une passe plein écran qui n'a rien à faire ne se dessine pas** (`ChocEcran.AddRenderPasses` sort avant). Ne pas utiliser `FullScreenPassRendererFeature` avec « Fetch Color Buffer » : il copie toute l'image à chaque fois. Écrire dans une nouvelle texture, puis `cameraColor = nouvelle`.

## Mesuré, gardé (M4 Pro, 3024x1898)

| Défaut | Correction | Avant | Après |
|---|---|---|---|
| Écorcés vivants avec le `clip` de la brûlure, qui ne sert qu'à leur mort (50 monstres) | `MAT_Ecorce_Vif`, sans découpe ; racines et crânes du sol aussi | 36,0 ms | 18,6 ms |
| Onde du coup 3 : bruit calculé sur tout le disque, même vide (pic du coup 3) | sortie anticipée de `_G_ONDE` et des bouffées dans `FX.shader` | 36,2 ms | 27,7 ms |
| Brume à la taille de l'écran (2026-12-22) | plafonnée à 540 lignes | 31,9 ms | 20,2 ms |

## Mesuré, gardé (RX 6950 XT et Ryzen 7 5800X, éditeur, 2560x1440, 2026-12-25)

| Défaut | Correction | Avant | Après |
|---|---|---|---|
| Découpe des Écorcés et onde du coup 3 (tableau du dessus), 100 monstres figés | les mêmes | 86 fps, carte 11,6 ms | 105 fps, carte 7,4 ms |
| 100 monstres lisent la position de tous les autres, deux fois par image | `Ecorce.ici` | processeur 11,4 ms | 8,4 ms |
| Un graphe d'animation par monstre | `Ecorce.Animer`, un seul graphe | processeur 8,4 ms | 6,8 ms |
| Lueur des yeux de tous les monstres à chaque pas de la brume (100 figés) | près du rayon, plus une table | carte 6,5 ms | 5,2 ms |
| Ombre au pied de tous les monstres, pour chaque pixel du sol (100 figés) | grille `_HordeCases` | carte 5,55 ms | 5,2 ms |
| Passe « Choc » toujours dessinée, avec une copie de l'image | `ChocEcran` | carte 3,65 ms | 3,25 au calme, 3,45 en combat |

Les cinq dernières ensemble, monstres actifs : 10 monstres 222 → 240 fps, 50 monstres 123 → 144, **100 monstres 70 → 105**. Image : trajectoires et os identiques, sol et « Choc » identiques au pixel près, brume à 0,02 niveau sur 255 en moyenne et 4 au plus. Pas encore vérifié sur Mac.

## Essayé, sans gain ou refusé : ne pas refaire

- Sur la RX 6950 XT, 50 monstres, sans gain net : ombres en 2048, bloom en qualité normale, texture opaque coupée, particules cachées, boucles des flaques de `Sol.shader` (corps et yeux). Avec perte visible, donc non : MSAA coupé (0,9 ms), ombres coupées (0,6 ms).
- Rendu allégé (touche F) sur la même carte : pas de gain de fps net en foule, 1,3 ms de moins au pic du coup 3.
- Sur M4 Pro, sans gain : MSAA 2 ou 1, texture opaque coupée, bloom en qualité normale, ombres douces moins fines, passe Choc sautée, tri des monstres par rayon, bruit 8 bits, sortie anticipée de la colonne et de la couronne.
- `Cull Back` sur l'Écorcé : des lamelles d'écorce disparaissent.
- Le LOD de maillage ne réduit pas le coût d'animation : Unity déforme toujours le niveau 0.

## Pistes mesurées, pas faites

- Sur M4 Pro seulement : ombres en 2048 au lieu de 4096, 0,8 ms de moins à 10 monstres, 2,6 à 50. Brume à 400 lignes : environ 1 ms.
- L'éditeur prend à lui seul environ 3 ms par image à 100 monstres : mesurer aussi sur un build avant d'aller plus loin.
- La brume reste l'effet le plus cher : 1,6 ms sur 5,5 à 50 monstres, avant la correction des lueurs.

## Selon la carte graphique

| | Apple | AMD | NVIDIA |
|---|---|---|---|
| Agrandissement sans autre changement (touche F, échelle 0,77) | MetalFX Spatial | FSR 1 | FSR 1 |
| Agrandissement temporel livré avec Unity | MetalFX Temporal | FSR 2 ; FSR 3 et 4 en Direct3D 12 seulement | DLSS 4 |

- **Windows reste en Direct3D 11** : Direct3D 12 a fait perdre la carte à l'entrée en jeu sur une RX 6950 XT (commit `575e119`). Donc ni FSR 3 ni FSR 4 pour l'instant.
- **Agrandissement temporel** (FSR 2 et plus, DLSS, STP) : URP 17.7 ne l'active que MSAA coupé, et ne donne la vitesse des pixels que pour les objets opaques. Nos effets sont transparents : risque de traînées fantômes, donc de perte visible. Pas essayé.
- **Changer d'agrandisseur en jeu** : `SetUpscaler(id)` sur le pipeline en cours. Changer seulement l'asset laisse le bilinéaire, sans message.
- **Passe de profondeur d'abord** (`Depth Priming`), utile surtout hors Apple : URP la refuse tant que le MSAA est actif.
- Le `clip` coûte aussi ailleurs : [NVIDIA](https://developer.nvidia.com/blog/advanced-api-performance-shaders) prévient qu'il peut couper le tri par profondeur anticipé. Sur AMD, le retirer a bien servi (tableau du 2026-12-25). Non mesuré sur NVIDIA.

## Mesurer sans se tromper

- Rendu forcé (`cam.Render()`) dans une texture à la taille de l'écran, lecture d'un pixel pour attendre la carte, scène figée. Alterner ancien et nouveau, garder la médiane, ajouter un témoin qui ne change rien : son écart est le bruit de la mesure.
- Comparer les images sur tout le sort, pas sur une seule vue, puis regarder en grand.
- **Des monstres figés cachent le coût du processeur** : 105 fps figés, 71 dans la vraie mêlée. Mesurer les deux.
- Sous Windows, `FrameTimingManager` donne le temps de la carte et du processeur séparément. Celui de la carte est stable à 2 % ; les fps bougent beaucoup plus. Écarter le premier passage après une réimportation.
- Prouver qu'un changement de code ne change rien au jeu : `Time.captureDeltaTime = 1/60`, `Random.InitState`, puis comparer positions et os sur 10 s. À pas fixe, deux parties sont identiques au bit près.
- Comparer deux shaders dans la même image figée, `dithering` de la caméra coupé, sinon son grain cache l'écart. Refaire le test dans une foule serrée : le défaut de la grille pleine n'apparaissait que là.
- `Essai.Lancer` remplit la console de « JobTempAlloc » : ses centaines d'images d'un coup en sont la cause, pas le code testé. Pour les sorts, les instants à photographier sont des numéros d'image ; pour les coups, la valeur de V.
- Geler un coup : `Ecorce.fige = true` d'abord, sinon un monstre qui touche l'orc casse le combo.
- Skills utilisés : `analyze-profiler-captures`, `unity-cli`. Sur Mac, le profileur ne donne pas le temps de la carte graphique.
