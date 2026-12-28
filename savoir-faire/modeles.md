# Savoir-faire : modèles

Personnages, monstres, armes, cheveux, matières. Lire d'abord [general.md](general.md).

## Règles demandées par l'utilisateur

| Règle | Vaut pour | Vient de |
|---|---|---|
| Rester au plus près de la maquette : après chaque passe, rendu à côté de la référence, écarts listés puis corrigés. | tout modèle avec maquette | orc v1 et v2 |
| Faire le tour complet du modèle avant de retoucher : corps, tenue, arme, rendu. Liste numérotée de défauts, puis accord. | refonte d'un modèle | orc v2, 2026-12-22 |
| Pas de cheveux en gros blocs : des mèches séparées, en couches, avec des cheveux isolés. | cheveux, barbe, sourcils, fourrure | orc v3, 2026-12-22 |
| Cuir, tissu et métal réalistes : partir de vraies surfaces scannées, pas seulement de bruit calculé. | toutes les matières | orc v3, Écorcé |
| Pour un monstre, chercher aussi des références de matières (bois, corne, os). | monstres | Écorcé |
| L'arme de l'orc est lourde, à deux mains, avec une très grande lame. La main droite tient le milieu du manche, pas le bord de la garde. | arme de l'orc, armes lourdes | combo VFX, 2026-12-21 |
| Pour agrandir l'arme, agrandir la lame seule. Le manche ne change pas. | arme de l'orc | lame Tryndamere, 2026-12-22 |
| Garder la silhouette crantée de la lame : les effets du combo en dépendent. | arme de l'orc | validée le 2026-12-22 |
| Placer chaque accessoire là où il serait vraiment attaché : le ruban est au bout du pommeau, pas au milieu du manche. | rubans, sangles, bijoux | orc v2 |
| Le monstre doit aller avec l'orc et l'arène, et sa silhouette doit se lire dans la brume. | monstres | Écorcé |
| Tous les monstres, boss compris, ont les yeux qui luisent cyan au fond des orbites, comme l'Écorcé. | monstres, boss | monstres de l'acte 1, 2026-12-26 |
| Le second héros (lanceur de sorts et soigneur) est une femme morte-vivante, embaumée, avec un bâton porté dans le dos : la Veuve de lune, croissant d'argent et magie blanc argenté. | second héros | choisie parmi quatre bâtons, le sablier refusé, 2026-12-23 |
| Cheveux, bottes et voiles se finissent au niveau de la planche : mèches libres et ondulées à pointes argentées, plis et couches du cuir, tissu fin plissé et usé. Un volume juste mais lisse ne suffit pas. | tout personnage | Veuve de lune v1, 2026-12-23 |
| De face, le modèle doit être aussi beau que la planche : comparer visage, buste et silhouette en grand, même échelle, et corriger avant de montrer et avant d'animer. | tout personnage | Veuve de lune v2, 2026-12-23 |
| Le visage porte le caractère : sculpter les plans (pommettes, joues creuses, arcades, lèvres), peindre ombres et grain de peau, encadrer par les cheveux. Un visage lisse et simple est refusé. | tout personnage | Veuve de lune v2, 2026-12-23 |

## Pièges constatés

- **Regarder la lumière avant de remodeler.** Le plus gros écart entre l'orc et la maquette venait de l'éclairage Unity : ambiance presque nulle et reflets coupés, donc ombres noires et métal plastique.
- **Pièces à l'envers.** Cheveux, épaulière, plastron et sabre avaient leurs faces retournées. Contrôler le volume signé de chaque pièce avant l'export (`modele.py` le fait).
- **Taches noires dentelées** : normales facettées trop déviées dans les creux. Les adoucir dans les creux, garder les plans francs ailleurs.
- **À vérifier en jeu, sur toutes les poses** : peau qui perce le cuir, jour entre deux pièces, plaques qui se traversent, coin de tissu étiré en aiguille.
- **Textures** : donner plus de pixels au visage et aux mains, moins aux cheveux. L'atlas du corps n'était rempli qu'à 23 %.
- **Couleurs** : les mesurer sur la maquette. La peau semblait trop jaune ; elle avait la bonne teinte (45°), mais était trop claire et trop uniforme.
- **Os et corne** : sans texture libre trouvée, une matière calculée passe si elle a moins de grain que le bois, plus d'ivoire et peu de fissures.
- **Maquettes dessinées par GPT Sol** : les vues se contredisent (bâton sur une épaule de face, sur l'autre de dos). Il compte mal (quatre plaques au lieu de trois) et inverse les mains. Contrôler côté gauche et droit, nombre de pièces et hauteurs avant de modéliser. Un gros plan de l'image validée, joint à la demande, corrige mieux qu'une phrase.
- **Taille à côté de l'orc** : il mesure 2,18 m debout, mais son crâne est à 2,00 m en garde. Comparer à la garde, celle qu'on voit en jeu.
- **Monstre découpable** : la lame le tranche en direct. Sections fermées, UV et normales interpolées à la coupe (`Decoupe.cs`).

## Recettes

### Orc, modèle de base (2026-12-21)
- **Skills** : `creature-artist` (demandé par l'utilisateur) ; `stylized-style` consulté.
- **Références** : `blender/maquette.webp` (face, profil, dos, visage, arme).
- **Fabrication** : `../blender/orc_blademaster_opus/scripts/`. Volumes sculptés par le calcul, puis plaques d'armure découpées et pliées. Sept passes comparées à la maquette.
- **Autres essais, non retenus** : `orc_blademaster` (Copilot, skill `blender-director`), rendu lisse et plastique ; `orc_blademaster_astra` (Copilot, skill `creature-artist`), plus anguleux.

### Orc v2, refonte (validé le 2026-12-22, commit `2dfba7c`)
- **Skills** : aucun skill de modélisation chargé.
- **Références** : la maquette, comparée vue par vue.
- **Fabrication** : `../blender/orc_blademaster_opus_v2/scripts/` : `modele.sh "groupes"`, puis `cuire.sh`, puis `capturer.sh apres`. Scripts zsh, ne pas les lancer avec `bash`.
- **Ordre qui a marché** : rendu, bugs nets, silhouette, visage et mains, armure, sabre et textures.
- **Défauts restants** : petit jour au coude gauche, filet d'ombre à la ceinture dans le dos.

### Cheveux de l'orc, v3 (validé le 2026-12-22, commit `0892ae6`)
- **Skills** : aucun skill dédié chargé (`hair-groom` existe, pas essayé).
- **Références** :
  - [80.lv, cheveux de jeu](https://80.lv/articles/techniques-for-game-character-hair-creation) : couches de base, de rupture, puis cheveux fous.
  - [Yelzkizi, bandes de cheveux dans Blender](https://yelzkizi.org/how-to-make-hair-cards-in-blender/)
  - [Scheuermann, ATI 2004](https://web.engr.oregonstate.edu/~mjb/cs557/Projects/Papers/HairRendering.pdf) : deux reflets décalés le long du brin.
  - [Ben Golus, alpha to coverage](https://bgolus.medium.com/anti-aliased-alpha-test-the-esoteric-alpha-to-coverage-8b177335ae4f) : bords fins sans scintillement.
- **Fabrication** : `hair.py` (bandes posées, queue en 13 mèches qui se séparent), `matieres.py meches` (texture des brins), `Assets/Orc/Shaders/Cheveux.shader`.
- **Refusé** : la version v2 en grosses mèches pleines, trop en bloc.
- **Défaut restant** : nuque coupée un peu droit.

### Matières de l'orc, v3 (validé le 2026-12-22, commit `0892ae6`)
- **Sources** : ambientCG, [licence CC0](https://docs.ambientcg.com/license/) : Leather032, 033A, 037, 039 ; Fabric030, 036, 066 ; Metal009, 038, 046B, 048B, 062C.
- **Références** : [Adobe, usure des arêtes de métal](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/effects/generators/metal-edge-wear).
- **Fabrication** : `matieres.py matieres` empile 8 matières (peau, cuir, peau de bête, gros tissu, tissu fin, acier, or, laque). `Solide.shader` les répète à l'échelle réelle par-dessus la couleur cuite. Poussière sur les bottes, crasse dans les creux.
- **Défauts restants** : pointe de lame très claire en pleine lumière, trame du tissu visible surtout de près.

### Lame Tryndamere (validée le 2026-12-22, commit `722ea97`)
- **Références** : Tryndamere (League of Legends) pour la forme, une image de Lost Ark pour la façon de la traîner.
- **Fabrication** : `../blender/orc_blademaster_opus_unity/scripts/tryndamere.py` (`forger`), lancé en premier par `tout.sh`. Lame de 2,08 m, 0,72 m au plus large, dos à crans ; l'orc mesure 2,18 m.
- **Écarté** : même forme à 1,83 m ; lame droite de 2,47 m façon Lost Ark, qui risquait de traverser le décor.

### Écorcé, monstre de la brume (look validé le 2026-12-22, commit `a6c652b`)
- **Skills** : `creature-artist` ; `animation` consulté.
- **Références** : maquette dessinée par GPT Sol via Copilot (`../blender/ecorce_concept/v2/maquette_sol.png`, `design_sol.json`) : silhouette élancée, dos hérissé, grandes mains, pieds en racines. Photos de bois de cerf sur Wikimedia Commons, regardées sans être reprises.
- **Sources** : Poly Haven `bark_willow`, `bark_willow_02`, `wood_trunk_wall` ; ambientCG `TreeEnd004`. Toutes CC0, détail dans `ref/SOURCES.md`.
- **Fabrication** : `../blender/ecorce_concept/v2/scripts/` : `modele.py`, puis `jeu.py` avec `maille 36000`, `clips`, `cuire 4096`. De 197 000 à 36 000 triangles sans différence visible. Ensuite menu Orc > « 1 bis », puis « 3 bis ».
- **Ce qui marche dans la brume** : les yeux d'abord, puis la silhouette, et un cœur qui luit dans la cage thoracique.
- **Corrigé en route** : os trop proche du bois, traits cyan trop forts sur le torse, bois trop sombre et yeux perdus une fois dans Unity.
- **Écarté** : fantôme trop cartoon ; dix autres concepts dessinés par Copilot. La Meute et le Colosse restent des idées.

### Veuve de lune, second héros (2026-12-24)
- **Références** : planche dessinée par GPT Sol via Copilot (`../blender/veuve_de_lune/planches`), comparée de face, en grand.
- **Sources** : tête et mains parties du modèle de base de Blender Studio (CC0) ; mêmes matières ambientCG (CC0) que l'orc v3.
- **Fabrication** : `../blender/veuve_de_lune/modele/scripts/` : `faire.sh` (pièces en parallèle), `modele.py`, `verif.py`, `rig.py` (134 os), `anim.py` (repos, marche, course, incantation), puis `jeu.py` avec `maille`, `cuire`, `fbx`. De 681 000 à 237 000 triangles. Cheveux par la méthode de l'orc v3.
- **Avant de commiter un FBX** : Blender y écrit le chemin complet du fichier d'origine. Le remplacer, le dépôt est public.
- **Refusé** : v1, visage lisse et cheveux, bottes et voiles trop simples.

### Taille de l'orc (0,75 m au départ, accepté le 2026-12-28)
- **Règle de l'utilisateur** : les monstres et le décor gardent leur taille, lui seul grandit, avec une limite pour l'acte 1. Vaut pour : tout héros, tout lieu de géants.
- **Fabrication** : `Orc.Base` et ses dérivés. Caméra, portée, traînées, sorts, lumières et poussière sont multipliés par sa taille ; à 2,18 m rien ne change, images comparées à celles d'avant.
- **Un nouveau sort** : écrire ses longueurs pour 2,18 m, puis les multiplier. Le juger à 0,75 m et à 2,18 m.

### Élite de l'acte 1 (aspect choisi le 2026-12-28, verdict en jeu attendu)
- **Choix** : bois mort presque blanc, os en pierre de lune, anneau brisé derrière la tête, parmi trois directions. Les petits ne changent pas : on la reconnaît de loin.
- **Fabrication** : aucun modèle refait. `_Lune` dans `Solide.shader` sépare os et bois par leur clarté dans l'atlas et change leur couleur. Anneau de onze éclats : `blender/acte1_bois/scripts/barrage.py`, `Anneau.cs`, `Sceau.shader` (`_S_ANNEAU`). À sa mort, l'élite brûle en argent et les éclats tombent un par un.
- **Corrigé en route** : la lumière cyan de son cœur teignait tout le bois blanc, divisée par trois ; éclats trop gros et veinés comme une bande dessinée, avant des faces sombres et des tranches claires ; os trop blancs, relief perdu.
