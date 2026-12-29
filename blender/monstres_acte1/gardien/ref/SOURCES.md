# Sources du Gardien enchaîné

Fichiers de `ref/tex/` (non copiés dans le dépôt) :

| Fichier | Origine | Licence | Usage |
|---|---|---|---|
| `dark_rock_02_{Diffuse,Displacement,Rough}_2k.png` | Poly Haven, https://polyhaven.com/a/dark_rock_02 | CC0 | pierre des blocs : couleur, relief taillé dans la forme, brillance |
| `rusty_metal_04_{diff,disp,rough}.jpg` | Poly Haven, https://polyhaven.com/a/rusty_metal_04 | CC0 | fers, cage, chaînes |
| `marble_cliff_02_disp.jpg` | Poly Haven, https://polyhaven.com/a/marble_cliff_02 | CC0 | rides de la peau (relief seulement) |
| `Leather033A_Color.jpg` | ambientCG, https://ambientcg.com/a/Leather033A | CC0 | craquelures de la peau (clarté seulement) |
| `Fabric066_*.jpg` de `commun/tex/` | ambientCG, voir `commun/SOURCES.md` | CC0 | trame du linge |

- Forme : sculptée par script en champs de distance avec `blender/acte1_pierre/scripts/champ.py` (numpy et OpenVDB de Blender).
- Modèle, squelette, chaînes, animations : faits par script, aucune capture ni vidéo de référence, aucune courbe reprise.
- Aperçus regardés puis écartés : `rust_coarse_01`, `rusty_metal_02`, `rusty_metal_05`, `fever_tree_bark` (Poly Haven, CC0).

## Étape B : effets de sol et `Moulinet`

Regardé pour comprendre le geste et le rythme. Aucune image gardée dans le dépôt, aucune courbe reprise.

| Page ou clip | Statut | Ce qui en a été retenu |
|---|---|---|
| Deux clips de Lost Ark donnés plus tôt par l'utilisateur (Slayer « Final Blow », Berserker « Crime Hazard »), en planches d'images hors dépôt | regardés image par image | éclair d'une à deux images ; poussière pâle qui part en rond en 0,1 à 0,2 s ; bord de cratère sombre et déchiré ; morceaux qui restent |
| https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3 | lue | silhouette d'annonce reconnaissable, coup actif très court, le retour est la phase la plus longue et c'est là qu'on frappe |
| https://www.frontiersin.org/journals/bioengineering-and-biotechnology/articles/10.3389/fbioe.2024.1449465/full et https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9008721/ (lancer du marteau) | consultées par le résumé du moteur de recherche seulement | élans, puis trois ou quatre tours ; un pied pivote, l'autre pousse et se repose à chaque tour ; point bas de la masse en double appui |
| https://gamevfxdb.com | inaccessible depuis cette machine (connexion refusée, deux essais) | rien |

- Dalles cassées, pierres, poussière et étincelles : faites par script dans `scripts/effets.py`. La pierre reprend `dark_rock_02` (Poly Haven, CC0) ci-dessus ; la poussière est du bruit calculé, sans image.

## Étape B : `Fleau`

| Page | Statut | Ce qui en a été retenu |
|---|---|---|
| https://www.zeldaspeedruns.com/tp/boss/darkhammer | lue par l'outil de lecture | il fait tourner la masse au moins 1,5 s avant de pouvoir la lancer |
| Résumés de recherche sur les boss à boulet et chaîne (Nioh, Onryoki ; Phantom Blade Zero, The Crusher) | résumés du moteur de recherche seulement | on esquive de côté au moment où le boulet quitte la main ; le retour de la chaîne est un second danger |
| https://mobalytics.gg/gamebase/guides/phantom-blade-zero-the-crusher-and-the-saw | refusée par le site (403) | rien |

- Aucune image ni courbe reprise. Pas de nouvelle texture.

## Étape B : `Herse`

- Aucun article trouvé sur une cage qui se resserre ; seulement des résumés de recherche sur l'annonce des attaques, consultés. Le sort vient de la conception du contrat.
- Barreaux dessinés à la main par script (`scripts/herse.py`) avec les outils et le fer rouillé de ses fers. Pas de nouvelle texture.

## Étape B : `Cage`

| Page | Statut | Ce qui en a été retenu |
|---|---|---|
| Résumés de recherche sur les rayons qui balaient et les piliers qui abritent (Returnal, Path of Exile 2, Gunfire Reborn, Guild Wars 2) | résumés du moteur de recherche seulement | un rayon se lit quand il va dans un seul sens ; un abri qui n'est pas clairement un abri trompe le joueur ; un effet qui cache la zone de danger gêne |

- Lumière, brume, poussière de craie et écailles : calculées par script (`scripts/phare.py`, `scripts/effets.py`). La pierre blanchie reprend `dark_rock_02` (Poly Haven, CC0). Pas de nouvelle texture.

## Étape B : `Chute`

| Page | Statut | Ce qui en a été retenu |
|---|---|---|
| Résumés de recherche sur les géants qui tombent (Dark Souls 2, The Last Giant ; Dark Souls 3, Yhorm ; Dragon's Dogma 2 ; Dragon Quest Heroes) | résumés du moteur de recherche seulement | on passe entre les jambes ; une fois à terre, c'est la tête qu'on frappe |

- La vitesse de la chute n'est pas dessinée : c'est celle d'une barre de 11 m qui bascule sous son poids (`tombe` dans `scripts/clips.py`).
- Aucune image ni courbe reprise. Pas de nouvelle texture.
