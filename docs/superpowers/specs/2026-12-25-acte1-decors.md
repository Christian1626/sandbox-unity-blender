# Décor de l'acte 1 : contrat commun

Date : 2026-12-25. Statut : en construction, demandé par l'utilisateur (« je veux le rendu final dans Unity »), choix de détail délégués au directeur (session principale).

## Ce que l'utilisateur veut

- L'environnement complet de l'acte 1 dans Unity, au niveau de ses maquettes préférées, qu'il juge « parfaites ».
- **Le héros apparaît dans le lac noir** : ce premier plan doit donner l'ampleur du monde.
- Lieux choisis : lac noir, ossuaire du colosse, champ des vaincus, forêt de cendre, gorge de racines, rivière de bois, allée des gardes, porte aux ramures.
- Mélanger les idées et ajouter des éléments est permis, dans le thème.

Maquettes : `<dépôts>/unity-blademaster-evolution/2026-12-25_59_decors-acte1/planches/` : 01 porte-bois, 05 ossuaire, 07 siege, 08 eclat-lune, 09 lac, 12 cendres, 19 tunnel-racines, 21 allee, 23 ramures. À ouvrir et à garder sous les yeux. Captures du jeu actuel : `ref_lune.png` et `ref_plaine.png` un dossier plus haut. Spec du jeu : `docs/superpowers/specs/2026-12-25-demesure-design.md`.

## Le parcours

Linéaire, environ 400 m, sol plat (y = 0 partout, le jeu l'impose). Orc : environ 2 m, course 4,9 m/s.

```
 LAC NOIR -> gorge de racines -> OSSUAIRE -> rivière de bois -> CHAMP DES VAINCUS -> lisière qui noircit -> FORÊT DE CENDRE -> allée des gardes -> PARVIS ET PORTE
 (départ)       40 m               44 m          56 m                46 m                 14 m                    50 m                56 m               46 m
```

Repère de l'acte : X à droite, Z vers la porte, en mètres. Points de départ, que l'agent Ossature peut ajuster :

| Lieu | Centre (x, z) | Cap | Zone libre pour se battre |
|---|---|---|---|
| Lac | (100, 0), départ de l'orc à z = -14 du lieu | -10° | ellipse 30 x 34 |
| Gorge | (93, 58) | -12° | couloir, demi-largeur 4,5, long 40 |
| Ossuaire | (83, 106) | -14° | capsule longue de 44, rayon 11 |
| Rivière | (62, 156) | -28° | S, demi-largeur 4,5, long 56 |
| Vaincus | (38, 208) | -20° | disque 23 |
| Cendre | (14, 264) | -14° | disque 25 |
| Allée | (0, 322) | 0° | couloir, demi-largeur 5, long 56 |
| Porte | (0, 400), parvis de z = 354 à 400 | 0° | celle de `Porte.cs` |

La porte est à 21° à droite de la lune (réglage de son agent). Vu du lac, le château est à environ 14° à gauche de l'axe de l'acte, donc presque sous la lune, comme sur les maquettes.

## Repère d'un lieu (pour les modeleurs)

Chaque lieu est un préfabriqué : `Assets/Orc/Resources/Acte1/<Nom>.prefab`, avec `Nom` parmi `Lac`, `Gorge`, `Ossuaire`, `Riviere`, `Vaincus`, `Cendre`, `Allee`, `Lisiere`.
- Origine au centre du lieu, au sol. **+Z vers la sortie** (la suite du parcours), entrée côté -Z, +X à droite.
- **La lune est devant, un peu à gauche** (azimut -7° à -21° par rapport à +Z, hauteur 20°). Tout se voit donc à contre-jour quand on avance : la silhouette compte d'abord, la face tournée vers le joueur ne reçoit que le ciel et l'appoint. C'est le cas de la porte : reprendre sa recette.
- Rien dans la zone libre, sauf des objets bas (moins de 40 cm) ou qu'on traverse. Rien de haut au-dessus du passage à moins de 6,5 m du sol : la caméra est à 9 m derrière l'orc, 16° de plongée, donc à 4,2 m de haut.
- Composant `Lieu` (script fourni) à la racine : remplir `obstacles` (x, z, rayon, repère du lieu) pour tout ce qui arrête les pas, et `hauts` pour les morceaux qui peuvent se trouver entre la caméra et l'orc (ils fondront, l'agent Ossature s'en charge). Pas de collisionneur Unity : tout passe par `obstacles`.
- Objets répétés : mêmes maillages, plusieurs instances. Objets qui ne bougent pas : `static` inutile, mais une seule matière par famille.

## Passages d'un lieu à l'autre (demande de l'utilisateur, 2026-12-25)

« Le changement de scène doit être progressif, naturel, comme dans les jeux connus (WoW). » On marche d'une région à l'autre sans jamais voir de limite.
- **On annonce avant d'arriver.** Les premiers signes d'un lieu apparaissent 30 à 40 m avant lui, rares puis nombreux, et ses derniers restes traînent autant après. Deux lieux voisins se mélangent toujours : racines dans le lac, ossements dans la gorge, bois de cerf dès la fin de l'ossuaire, premières lances dans la rivière de bois, arbres qui noircissent et cendre fine à la sortie du champ des vaincus, statues brisées et pavés sous la cendre, piliers mêlés aux dernières statues.
- **Tout glisse ensemble** sur 25 à 35 m : sol, herbe, essences d'arbres, brume, poussière, teinte de l'air, cadrage de la caméra. Jamais au même endroit exactement : le sol change d'abord, puis les objets, puis l'air. Bords irréguliers, par taches et langues, jamais une ligne ni un dégradé uniforme.
- **Rien n'apparaît ni ne disparaît à vue.** Allumage des lieux et niveaux de détail cachés par la brume ou fondus ; aucun chargement, aucun saut de lumière ou de caméra.
- **Le relief du chemin guide** : une courbe, une racine, un talus cachent la suite, puis la découvrent. La grande vue d'un lieu s'ouvre à son entrée.

Kit de passage : chaque modeleur livre, en enfants directs d'un préfabriqué `Resources/Acte1/Semis_<Nom>.prefab`, 4 à 8 petites pièces de son lieu (moins de 3 000 triangles, enfant `Rayon` comme pour la lisière), par exemple éclats d'os et vertèbres, bois tombés, lances et boucliers, morceaux de statue et de socle, troncs noyés courts, pieux brûlés et cailloux de Lune. L'agent Ossature les sème avec une densité qui monte puis descend. L'agent Ciel, eau et sols mélange sols, brume et teinte.

## Conventions communes

- **`Rayon`** (pièces de `Lisiere` et de `Semis_*`) : enfant vide dont **`localScale.x`** est le rayon au sol en mètres, à l'échelle 1 de la pièce. 0 : on passe au travers. Pas la position.
- **Morceaux qui fondent** (`Lieu.hauts`) : leur shader comprend le mot-clé `_P_FONDU` et la valeur `_Fondu01`, exactement comme `Orc/Porte`.
- **Axe de la rivière**, dans son repère, pour z de -28 à 28 : `x = 6 sin(2 pi z / 56) cos²(pi z / 56)`, demi-largeur libre 4,5. Position et cap nuls aux deux bouts.
- **Sortie de l'ossuaire** : le crâne géant est à **droite** du passage (x de 4 à 13, z de 28 à 42), à l'extérieur du virage, pour laisser le château et la lune libres à gauche ; un de ses bois passe au-dessus du chemin à plus de 6,5 m. La rivière commence vers (-1,5 ; 26,5) dans le repère de l'ossuaire.

## Lumière cuite : mêmes directions pour tous

Dans le repère de l'acte (+Z vers la porte, X à droite, Unity), vers la lumière :
- **Lune** : azimut -21° (à gauche de +Z), hauteur 19,8°, soit `(-.337, .339, .878)`.
- **Appoint** : `(-.26, .62, -.74)`, donc depuis le dos du joueur, en haut. C'est le global `_Appoint` que pose `Porte.cs` : ne pas le changer.
- Un lieu de cap `h` cuit avec ces deux vecteurs tournés de `-h` autour de Y. Azimut de la lune vu du lieu : lac -11°, gorge -9°, ossuaire -7°, rivière +7°, vaincus -1°, cendre -7°, allée -21°.
- Ce qui porte une vraie ombre dans le jeu ne cuit pas la part de lune, et l'inverse. Une ombre portée ne doit pas éteindre toute la zone de combat.

Leçons de la porte (`<dépôts>/blender/porte_ramures/banc/recette-porte.md`, à lire en entier) : fonds noirs dans un petit maillage à part, sinon les niveaux de détail les suppriment ; `bakeAxisConversion` désactivé ; normales pondérées par l'aire ; chemins locaux effacés du FBX ; comparer les niveaux de détail au cadrage du défaut avant toute correction. Os et bois de cerf un ton plus sombre que ceux de la porte, jugés trop blancs face à la maquette.

## Budget d'un lieu

- 400 000 triangles au plus au niveau de détail 0, Mesh LOD d'Unity généré à l'import (comme `Porte.fbx`), 4 matières au plus.
- Aucune lumière ajoutée. Pas de `clip` permanent. Pas de transparence plein écran.
- Textures : réutiliser celles du projet d'abord. Nouvelle texture : CC0 seulement, 2048 au plus, source et licence notées dans le rapport.
- Ne faire en détail que ce qui se voit à moins de 25 m. La brume est opaque vers 55 m.

## Style

L'orc est l'étalon : fantasy 3D stylisé, proportions crédibles, matières détaillées, ni cartoon ni photo. Formes franches d'abord, usure et mousse ensuite. Asymétrie, rien d'aligné à la règle. **Pas de torches, pas de feu, pas de cyan** (réservé aux monstres), **pas de rouge orangé** (réservé à la lame). Lune et éclat de Lune : blanc froid. Lire `savoir-faire/general.md`, `modeles.md`, `ambiance.md`, `performances.md` avant de commencer et charger les skills de la recette la plus proche.

## Qui touche à quoi

| Agent | Fichiers à lui |
|---|---|
| Ossature | `Acte1.cs`, `Lieu.cs`, `Arene.cs`, `Ecorce.cs`, `Orc.cs`, `Nature.cs`, `Corbeaux.cs`, `Porte.cs` après son agent |
| Ciel, eau et sols | `Ciel.shader`, `Ciel.hlsl`, `Sol.shader`, `Herbe.shader`, `Brume.shader`, `Acte1.hlsl`, `Poussiere.shader` |
| Modeleurs | seulement des fichiers neufs : `Modele/Acte1_<Nom>.fbx`, `Materiaux/Acte1/`, `Textures/T_Acte1_*`, `Resources/Acte1/<Nom>.prefab`, `Shaders/Acte1_*.shader`, `Scripts/Editor/Acte1_<Nom>.cs` (classe `partial Construire`) |

Un fichier d'un autre a besoin d'un changement : l'écrire dans le rapport, ne pas le faire. `Orc/Porte` (pierre, chêne, fer, os) et `Orc/Nature` (écorce, roche) se réutilisent tels quels avec de nouvelles matières ; un aspect qui manque va dans un shader neuf.

## Méthode

- Chaque agent travaille dans son propre worktree et sa propre branche, partis de `acte-1`. Commits locaux autorisés et attendus, en anglais comme l'historique (`feat: ...`). **Jamais de push.** Ne pas toucher `main`, `spell`, `perf`, ni le dossier principal.
- Sources Blender : `<dépôts>/blender/acte1_<nom>/scripts`, copiées dans `blender/` du dépôt. Blender en arrière-plan seulement.
- Unity : une copie à soi (`cp -cR` de Assets, Packages, ProjectSettings, Library), éditeur sans fenêtre piloté par `unity command script eval`. **Prendre un tour avant de l'ouvrir** : `/private/tmp/claude-501/s/000554023410/scratchpad/acte1/tour.sh prendre <nom>`, puis `rendre <nom>` dès qu'on n'en a plus besoin, après avoir fermé l'éditeur. Trois tours en tout. Faire le plus possible dans Blender avant. Ne jamais fermer un Unity qu'on n'a pas lancé. Jeu muet.
- Commandes courtes, ou en arrière-plan.
- **Commit local à chaque étape qui tient debout**, même imparfaite : une coupure peut arriver à tout moment. Livrer d'abord une version simple de tout ce qui est demandé, puis affiner.
- Se juger avec la caméra du jeu (9 m, 16°) et avec le cadrage de la maquette. Regarder chaque image en grand, lister les défauts, corriger, regarder encore, au moins deux passes. Comparer côte à côte avec la maquette et avec l'orc.
- Garder toutes les images, essais ratés compris, dans `<dépôts>/unity-blademaster-evolution/2026-12-25_61_acte1/<nom>/`.
- Rapport final court, en français : ce qui est fait, SHA, 3 à 5 meilleures images (chemins complets), écarts avec la maquette, défauts connus, non vérifié, demandes aux autres agents.
