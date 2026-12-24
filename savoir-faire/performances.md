# Savoir-faire : performances

À lire avant d'écrire ou de modifier un shader, une matière, un effet, un monstre ou un réglage de rendu. Lire d'abord [general.md](general.md).

Le jeu est limité par la carte graphique, pas par le processeur. Règle de l'utilisateur : gagner des FPS **sans perte visible**, chaque idée jugée avec un temps mesuré et une différence d'image.

## À vérifier avant de livrer

1. **Pas de `clip` ni de `discard` sur un objet qui n'est pas découpé en ce moment.** Même quand il ne coupe rien, la carte ne sait plus ce qui est caché derrière : elle éclaire toutes les couches. Si l'objet n'est découpé qu'à sa mort, deux matières : pleine tant qu'il vit, découpée ensuite. Dans `Solide.shader` : mot-clé `_ENTIER`, file 2000 (`Construire.Entier`).
2. **Un effet transparent sort du shader avant ses calculs chers** là où le résultat est nul de toute façon : pas encore né, fini, hors du front de l'onde. `[branch] if (…) return 0.;` avant le bruit. La borne se calcule avec le pire du bruit, et se vérifie avec une borne volontairement fausse, qui doit se voir.
3. **Compter les couches.** Vingt disques transparents presque vides posés l'un sur l'autre coûtent vingt fois l'écran. Un quad à peine plus grand que ce qu'il montre.
4. **Mesurer au pire moment, pas au repos** : pic du coup 3 (V vers 70), puis 50 et 100 monstres. Le repos cachait les deux plus gros défauts.
5. **Mesurer chaque retouche seule** et retirer celles qui ne gagnent rien : elles compliquent le code.
6. **Nouvelle matière d'un objet présent en nombre** (monstre, débris, décor) : la regarder à 50 exemplaires avant de la valider.

## Mesuré, gardé (M4 Pro, 3024x1898)

| Défaut | Correction | Avant | Après |
|---|---|---|---|
| Écorcés vivants avec le `clip` de la brûlure, qui ne sert qu'à leur mort (50 monstres) | `MAT_Ecorce_Vif`, sans découpe ; racines et crânes du sol aussi | 36,0 ms | 18,6 ms |
| Onde du coup 3 : bruit calculé sur tout le disque, même vide (pic du coup 3) | sortie anticipée de `_G_ONDE` et des bouffées dans `FX.shader` | 36,2 ms | 27,7 ms |
| Brume à la taille de l'écran (2026-12-22) | plafonnée à 540 lignes | 31,9 ms | 20,2 ms |

## Essayé, sans gain ou refusé : ne pas refaire

- Sans gain : MSAA 2 ou 1, texture opaque coupée, bloom en qualité normale, ombres douces moins fines, passe Choc sautée, tri des monstres par rayon, bruit 8 bits, sortie anticipée de la colonne et de la couronne.
- `Cull Back` sur l'Écorcé : des lamelles d'écorce disparaissent.
- Le LOD de maillage ne réduit pas le coût d'animation : Unity déforme toujours le niveau 0.

## Pistes mesurées, pas faites

- Ombres en 2048 au lieu de 4096 : 0,8 ms de moins à 10 monstres, 2,6 à 50. Brume à 400 lignes : environ 1 ms.
- `Ecorce.Update` : 5,2 ms de processeur par image à 100 monstres (recherche des voisins).

## Selon la carte graphique

| | Apple | AMD | NVIDIA |
|---|---|---|---|
| Agrandissement sans autre changement (touche F, échelle 0,77) | MetalFX Spatial | FSR 1 | FSR 1 |
| Agrandissement temporel livré avec Unity | MetalFX Temporal | FSR 2 ; FSR 3 et 4 en Direct3D 12 seulement | DLSS 4 |

- **Windows reste en Direct3D 11** : Direct3D 12 a fait perdre la carte à l'entrée en jeu sur une RX 6950 XT (commit `575e119`). Donc ni FSR 3 ni FSR 4 pour l'instant.
- **Agrandissement temporel** (FSR 2 et plus, DLSS, STP) : URP 17.7 ne l'active que MSAA coupé, et ne donne la vitesse des pixels que pour les objets opaques. Nos effets sont transparents : risque de traînées fantômes, donc de perte visible. Pas essayé.
- **Changer d'agrandisseur en jeu** : `SetUpscaler(id)` sur le pipeline en cours. Changer seulement l'asset laisse le bilinéaire, sans message.
- **Passe de profondeur d'abord** (`Depth Priming`), utile surtout hors Apple : URP la refuse tant que le MSAA est actif.
- Le `clip` coûte aussi ailleurs : [NVIDIA](https://developer.nvidia.com/blog/advanced-api-performance-shaders) prévient qu'il peut couper le tri par profondeur anticipé. Gain non mesuré sur AMD ni NVIDIA.

## Mesurer sans se tromper

- Rendu forcé (`cam.Render()`) dans une texture à la taille de l'écran, lecture d'un pixel pour attendre la carte, scène figée. Alterner ancien et nouveau, garder la médiane, ajouter un témoin qui ne change rien : son écart est le bruit de la mesure.
- Comparer les images sur tout le sort, pas sur une seule vue, puis regarder en grand.
- Geler un coup : `Ecorce.fige = true` d'abord, sinon un monstre qui touche l'orc casse le combo.
- Skills utilisés : `analyze-profiler-captures`, `unity-cli`. Sur Mac, le profileur ne donne pas le temps de la carte graphique.
