# Savoir-faire : ambiance et décor

Décor, sol, brume, lumière, couleurs. Lire d'abord [general.md](general.md).

## Règles demandées par l'utilisateur

| Règle | Vaut pour | Vient de |
|---|---|---|
| La brume a du volume, des particules et de la lumière. Jamais une simple nappe posée au sol. | brume, fumée d'ambiance | 2026-12-22 |
| De la brume aussi au centre de l'arène, plus légère autour de l'orc. | arène | 2026-12-22 |
| La lune agit sur les personnages : lumière, ombre et contre-jour, pas seulement une ombre au sol. | personnages et monstres | 2026-12-22 |
| Brume, ombres et lumière réagissent aux monstres comme à l'orc : creux autour du corps, sillage, ombres portées. | tout ce qui bouge | Écorcé, 2026-12-22 |
| La carte est grande : pas de petit cercle qui bloque. | arène | 2026-12-22 |
| Nombre de monstres réglable par le joueur, 10 par défaut. | horde | 2026-12-23 |
| Donjon linéaire, comme dans WoW : un chemin, des boss dans un ordre fixe. Pas de zone ouverte où l'on choisit sa route. | plan d'un donjon | carte « Carrefour » jugée trop libre, 2026-12-23 |
| Un acte alterne de grands espaces, où l'on se balade et où l'on se bat, et des passages étroits. Un couloir d'un bout à l'autre est trop linéaire. | parcours d'un acte | essai de l'acte 1, 2026-12-28 |
| Les éléments de décor restent dans la même direction artistique que le jeu. | décor | idées de décor, 2026-12-22 |
| Le premier plan du jeu montre l'ampleur du monde : le héros apparaît dans le lac noir, château et lune reflétés. | début d'un acte | maquettes de l'acte 1, 2026-12-25 |
| Passer d'un lieu à l'autre est progressif et naturel, comme dans WoW : les signes du lieu suivant arrivent avant lui, sol, objets, brume et teinte glissent ensemble, rien n'apparaît à vue. | tout parcours, toute transition de décor | acte 1, 2026-12-25 |
| Maquettes de référence de l'acte 1, jugées « parfaites » : porte aux ramures, lac noir, ossuaire, champ des vaincus, forêt de cendre, gorge de racines, allée des gardes, rivière de bois. Les mélanger ou les enrichir est permis, dans le thème. | décor de l'acte 1 | 2026-12-25 |
| La rivière de bois est un vrai fleuve de ramures, dense, comme sur sa maquette : pas des tas posés sur les bords. Mais les pieds de l'orc restent visibles, au repos comme en combat : là où il marche, les objets sont nombreux mais couchés (23 cm au milieu, 36 cm au bord du passage) ; la hauteur est pour les rives. | rivière de bois, tout sol fait d'objets | revue de l'acte 1, puis « dégage les ramures », 2026-12-26 |
| La lune et le haut du château se voient au premier plan du jeu. En marche, la caméra ne se recadre pas pour les garder : le joueur lève lui-même la vue (clic droit). | caméra de l'acte 1 | revue de l'acte 1, corrigée par « la caméra n'arrête pas de bouger toute seule », 2026-12-26 |
| La lune a l'air d'être au fond du ciel, derrière l'air et les nuages, comme sur une vraie photo. On ne doit pas deviner un modèle 3D : pas de boule éclairée de côté, pas d'ombre plus sombre que le ciel, pas de blanc brûlé. | lune, tout astre | lune « posée sur le décor », acte 1, 2026-12-26 |
| Des statues qui bordent un chemin regardent celui qui arrive, pas le but. | statues, gardes, tout personnage de décor le long d'une route | allée des gardes de l'acte 1, 2026-12-26 |
| Le dernier passage avant un boss s'élargit et se détache du reste du parcours : ici un pont, avec le vide à gauche et à droite. Le vide se voit du milieu, en courant : bord net sans parapet à moins de 9 m, statues espacées sur leurs piles, noir et sans brume derrière l'arête. | arrivée devant un boss | allée des gardes de l'acte 1, 2026-12-26 |
| L'eau ne bouge que là où on la touche, et ses rides restent où elles sont nées : elles se croisent, se déforment, meurent. Jamais d'anneaux parfaits centrés sur un corps et qui le suivent. Personne ne bouge : l'eau est un miroir. | lac, flaques, toute eau | « les ondulations de l'eau sont trop circulaires », orc et monstres, 2026-12-26 |
| Un objet unique et important a une matière riche, qui tient à 3 m : vraie roche, usure, cassures, profondeur. S'il est magique, une aura le dit de loin : lumière froide, lente et irrégulière autour de lui, jamais une bulle. Le joueur doit avoir envie de s'approcher. | éclat de Lune, tout objet qui servira à une interaction | « la texture fait beaucoup trop simple », « une sorte d'aura autour du caillou », 2026-12-26 |

## Pièges constatés

- **Image plate** : 90 % des pixels tenaient entre 44 et 71 sur 255. Mesurer la répartition avant de toucher aux lumières.
- **Reflets au sol** : les lampes qui éclairent l'orc de près font une tache beige sur la pierre mouillée. Les exclure du reflet.
- **Hachures dans la brume** : visibles en zoomant dans les ombres. Lisser le tirage des échantillons.
- **Sol répété tous les 64 m** : un grand repère unique réapparaîtrait. Décaler et varier.
- **Texture du sol** : elle noircissait à partir de 12 m de son centre. Vérifier loin du point de départ.
- **Coût** : la brume est l'élément le plus cher. Plafonnée à 540 lignes, l'image passe de 31,9 à 20,2 ms sans différence visible.
- **Horde** : la brume ne lit que les monstres voisins, par une grille. Trop réduire le détail des modèles casse crânes et bois.
- **Concepts de décor par GPT Sol** : il prend les tailles au mot, un petit élément devient invisible. Donner l'échelle et dire ce qu'on doit voir en premier.

- **Tube ou branche fabriqués par script, à l'envers** : on voit l'intérieur, éclairé du mauvais côté. L'arbre a l'air givré et tacheté de noir face à la lune. Vérifier le sens des triangles avant de toucher aux lumières.
- **Relief calculé à l'écran (`ddx`)** : au loin il dessine des carrés de 2 × 2 pixels. L'éteindre avec la distance.
- **Couleur vive plafonnée canal par canal** : l'orange vire au citron. Diviser la couleur entière par son canal le plus fort.
- **Texture sur un objet aplati** : avec une seule échelle pour les trois axes, le grain s'étire et la pierre a l'air poilue. Prendre l'échelle de chaque axe.
- **Objet noir sous la lune** : le liseré lunaire le blanchit, un corbeau devient une colombe. Baisser `lis` presque à zéro.
- **Arbre entre la caméra et l'orc** : l'effacer tout à fait en gardant son ombre. À moitié effacé, il laisse une trame de points. Pas pour un objectif, voir `general.md`.
- **Aura en cylindre autour d'un objet** : le bord du cylindre, vu par la tranche, dessine une bulle. Éteindre la lumière là où le rayon ne fait que frôler la surface, et déformer le rayon par un bruit lent.
- **Roche sculptée puis dépliée** : un dépliage direct donne des milliers d'îlots et des raccords déchirés. Déplier une copie lissée, puis cuire le relief depuis la vraie forme.

## Recettes

### Ciel de nuit et brume volumétrique (validés le 2026-12-22, commit `722ea97`)
- **Skills** : aucun skill dédié chargé.
- **Fabrication** : `BrumeVolume.cs` et `Brume.shader` (bancs de plusieurs mètres, rayons de lune, ombres), `Ciel.shader`, `Follets.cs` (six feux follets qui éclairent la brume). Le troisième coup la rougit et la chasse.
- **Refusé** : première brume, seulement au ras du sol.

### Brume au centre, sillage et lune sur l'orc (validés le 2026-12-22, commit `b8aa4e2`, par Copilot)
- **Skills** : aucun skill de décor retrouvé.
- **Fabrication** : `Sillage.cs`, `Brume.shader`, `Arene.cs`. Lune à 20°, ombres plus profondes. Le sillage suit le vrai déplacement et disparaît à l'arrêt.
- **Méthode** : avant/après à pose et caméra identiques, une vue de jeu et une à contre-jour.

### Contraste, lune et sol (validés le 2026-12-22, commit `3032a09`)
- **Skills** : aucun skill de décor chargé.
- **Fabrication** : menu Orc > « 5 Ambiance » (étalonnage, sol, racines, crânes), `Sol.shader`, `Lune.hlsl`. Trouées de nuages qui éclairent brume et sol au même endroit, flaques, feuilles mortes, crânes repris du modèle des monstres.
- **Coût** : environ +0,9 ms par image en Retina.
- **Limite** : racines et crânes sans collision.
- **Proposé, pas encore demandé** : panneau de touches qui se replie seul. Arbres morts et poussières floues : faits, voir « Nature morte et ciel ».

### Nature morte et ciel (2026-12-25, validé en entier)
- **Skills** : aucun skill de décor chargé.
- **Références** : [ambiances d'Unity](https://unity.com/en/blog/how-to-create-atmospheric-environments-on-a-budget) et [herbe instanciée](https://utkaka.github.io/posts/gpu-instanced-grass-in-unity), lues en résumé seulement. Lune en boule, remplacée depuis : voir « Lune voilée ».
- **Fabrication** : `Nature.cs` (formes faites au lancement, toujours les mêmes), `Corbeaux.cs` (vol), `Nature.shader` (écorce, roche, corbeau, gravier), `Herbe.shader` (herbe, feuilles), `Poussiere.shader` (poussière, braises, âmes, fumée des yeux), `Ciel.shader` (lune, montagnes, bord argenté des nuages, étoile filante), `Sol.shader` (ronds dans l'eau), `Vent.hlsl` (vent, souffle, corps, sol ouvert). Matières : menu Orc > « 11 Nature », dans `Resources/Nature`.
- **Ce qui marche** : silhouettes noires sur la brume claire ; ombres de branches au sol et dans la brume ; herbe dans les joints, couchée par les corps et l'explosion ; poussière visible seulement dans la lumière ; corbeaux qui s'envolent au troisième coup ; âme cyan qui monte d'un monstre tué ; herbe qui prend feu autour du cratère, puis reste noire une dizaine de secondes ; deux filets cyan qui s'enroulent et assemblent le monstre à sa naissance (même matière et même tampon que l'âme).
- **Filet de lumière** (âme, fumée des yeux) : grains régulièrement espacés qui se recouvrent sur un seul chemin. Tirés au hasard, ils font des points épars ; trop espacés, un collier de perles : plus le filet va vite, plus il faut les serrer.
- **Trait à travers le ciel** : dans un shader à branches, ne pas mesurer la taille du pixel avec `fwidth` ou `ddx`, le compilateur les déplace dans la branche et le bord se voit. La calculer depuis l'objectif (`_m11` et hauteur de l'écran).
- **Éclair lointain** : segments droits à angles vifs, une fourche qui s'éteint, un halo autour, et surtout les nuages qui s'allument derrière la montagne restée noire. Une courbe douce d'épaisseur égale fait un ver. Deux battements toutes les neuf secondes, jamais plus de trois par seconde, pour les yeux sensibles. Muet : le son « Orage » a été écarté.
- **Braise près de l'objectif** : plafonner sa lumière avant de l'étaler, sinon elle devient un disque plat.
- **Coût** : nul au total (3024 x 1898, avec contre sans : -0,5 ms à 10 monstres, -0,1 ms à 50 ; au pic du coup 3, -0,2 et +0,3 ms, dans le bruit). Le ciel a remboursé le reste : montagnes d'abord, puis nuages et étoiles seulement là où elles ne les cachent pas, 1 ms de gagnée contre l'ancien ciel.
- **Essais retirés** : éclaboussures sous les pieds, `Sillage.cs` lève déjà des grains à chaque foulée ; braises trop fortes en fin de vie, elles finissaient en points rouges de pointeur laser ; lichen pendu aux branches, invisible à la distance de jeu ; gravier clair et brillant, on aurait dit des cristaux.
- **Limites** : un arbre ne casse pas sous les coups ; les sorts passent au travers ; les corbeaux sont muets.

### Lune voilée (validée le 2026-12-26, version B sur trois)
- **Skills** : aucun chargé.
- **Sources** : cartes de la vraie Lune, [CGI Moon Kit](https://science.nasa.gov/svs/cgi-moon-kit) (NASA, domaine public). Photos mesurées, non gardées dans le dépôt, sur images.nasa.gov (domaine public) : `201408100002HQ` et `iss064e027820` (nuit claire), `NHQ202012290001` et `MAF_20210525_NOLAMoonrise1` (crépuscule), `NHQ202003090004` (nuages).
- **Leçons des photos** (lumière linéaire, moyenne du disque = 1) : une pleine lune est aussi claire au bord (0,98 à 1,15) qu'au centre ; l'ancienne tombait à 0,55, d'où la boule. Mers à 0,35 des terres claires. Au crépuscule, l'air devant la lune fait les trois quarts de sa lumière et les mers prennent la couleur du ciel. Derrière des nuages, halo à 0,8 du disque contre le bord et 0,47 à 1,6 rayon, et la bande de nuage passe du ciel au disque sans coupure.
- **Fabrication** : `lune.py` (`blender/acte1_ciel/scripts`) calcule une seule photo, `T_Lune` : poussière lunaire (Lommel-Seeliger), pas un éclairage de boule ; fissure faite en écartant deux plaques, leurs bords se répondent. `Ciel.shader` ne fait qu'**ajouter** cette lumière au ciel : la fissure a la couleur du ciel, jamais plus sombre. `Voile()` étire des nuages d'un seul tenant sur le disque, le halo et le ciel. Disque entier dans l'ancienne arène, fendu dans l'acte 1.
- **À régler dans l'image du jeu**, après étalonnage : terres claires vers 170 à 190 sur 255, rien au-dessus de 215. La maquette est à 192, l'ancienne lune à 240.
- **Poussière** : un grain clair devant le disque se lit comme une étoile plus proche que la lune. `Poussiere.shader` l'efface là.
- **Refusé** : la boule éclairée de côté, avec son ombre plus sombre que le ciel et ses fentes dessinées ; A, la même photo sans nuages, plus nette ; C, une lune entamée, un morceau détaché et ses débris.
- **Coût** : nul contre l'ancienne lune (Mac, éditeur, 2560 x 1440, même image figée) : +0,04 à +0,08 ms sur 14 ms, témoin à 0,02 ms près. Pas mesuré sous Windows.

### Décor de l'acte 1, huit lieux sur une route (validé le 2026-12-26, branche `acte-1`)
- **Skills** : aucun skill de décor retrouvé.
- **Références** : 27 maquettes dessinées par GPT Sol via Copilot, à partir d'une capture du jeu ; huit choisies par l'utilisateur.
- **Méthode** : un contrat commun d'abord (repère, cap, zone libre, sens de la lumière, budget, qui touche à quel fichier), `docs/superpowers/specs/2026-12-25-acte1-decors.md`, puis un modeleur par famille de lieux. Se juger avec la caméra du jeu, à côté de la maquette.
- **Route** : `Acte1.cs`, une seule table (centre, cap, sol, zone libre). Sol, monstres et ambiances en sortent ; la caméra n'en dépend pas. `Lieu.cs` : obstacles et morceaux hauts qui fondent. `Acte1.Voulu = false` rend l'ancienne arène.
- **Lieux** : scripts Blender dans `blender/acte1_*/scripts` et `blender/porte_ramures/scripts` ; menus Orc > « 12 Porte », « 13 … » et « Acte 1 » ; prefabs dans `Resources/Acte1`. Les pièces `Semis_*` sont semées dans les lieux voisins : c'est ce qui rend les passages progressifs.
- **Lumière** : la lune est derrière le décor. Part de lune, creux et appoint sont cuits dans le maillage, avec les mêmes directions pour tous. Ce qui porte une vraie ombre ne cuit pas la lune.
- **Mur ou tas de pierres** : fond noir dans un petit maillage à part, sinon les niveaux de détail le suppriment et la brume passe entre les pierres.
- **Rivière de ramures** : environ 5 000 bois posés par `ramures.py` et dessinés par instances (`Acte1_Ramures.cs`), couchés sous les pas par le shader. Refusés : des tas sur les bords, puis des bois hauts autour des pieds.
- **Sources** (CC0) : écorces et bois scannés de Poly Haven (`bark_willow`, `bark_willow_02`, `wood_trunk_wall`) ; corps des statues, Human Base Meshes de Blender Studio.
- **Sons** : voir [sons.md](sons.md). **Coût** : voir [performances.md](performances.md).
- **Limites** : cent monstres peuvent enfermer l'orc s'il court sans frapper ; la lune s'ovalise près des bords de l'image. Pas essayé sous Windows.

### Écran de chargement (validé le 2026-12-26, commit `5d99731`)
- **Skills** : aucun chargé.
- **Références** : cinq maquettes dessinées par GPT Sol via Copilot. Gardées : la lame, les lunes, la porte, une au hasard à chaque lancement. Écartées sans être refusées : le chemin de l'acte, les perles du collier.
- **Idée qui a plu** : la barre est un objet du jeu, pas un trait posé sur une image. La lame chauffe, huit lunes s'allument, la lumière monte entre les battants.
- **Fabrication** : pour chaque écran, deux vraies vues du jeu au même cadrage, rien de prêt et tout prêt, et une carte qui dit à quelle part du travail chaque point change (rouge : quand, vert : douceur, bleu : bord qui brille). `Chargement.cs`, `Chargement.shader`, images dans `Resources/Chargement`. Le lancement est découpé en étapes, voir [performances.md](performances.md).
- **Scripts** : `fabrique.py`, `film.py` et `outils/`, dans `unity-blademaster-evolution/2026-12-26_63_ecran-chargement`.
- **Peint par-dessus la vue** : seulement l'acier brûlant (croûte sombre, veines vives, d'après le relief de la lame). Les huit lunes sont dessinées dans le ciel du jeu, d'une copie, pour que leur reflet dans le lac soit vrai.
- **À vérifier** : la barre entière sur un écran très large (`CALE` dit de quel côté couper), et dans une vraie application : l'éditeur sans fenêtre n'appelle jamais `OnGUI`.
- **Limite** : en 4:3, les lunes des deux bouts sont coupées. Pas essayé sous Windows.

### Menu Options et pause (validés le 2026-12-26)

- **Choix** : « le voile », un bandeau sombre à droite, parmi cinq maquettes cliquables. Pas retenus : la lame qui chauffe, les lunes, la porte (les objets de l'écran de chargement, utilisés comme jauge de qualité), le chapelet.
- **Code** : `Options.cs` (table des réglages, sauvegarde, application), `OptionsVue.cs` (pause, souris, clavier, dessin). Une seule fonction, `Passer`, décrit le bandeau pour le dessiner et pour cliquer dedans.
- **Pause** : la boucle de jeu est retirée, comme derrière l'écran de chargement. Avec le temps à zéro seulement, l'essai échoue en cinq points : le code de la caméra et des corbeaux divise par ce temps.
- **Lettres** : police du système (Candara, Optima sur Mac), aucun fichier ajouté. Demandées à leur vraie taille, sans `GUI.matrix`, sinon floues. Leur couleur passe par `.gamma` : 211 sortait à 167.
- **Essais refusés** : « Faible » sans miroir, le lac se couvrait de points de braise ; « Flashs réduits » avec les rayons noirs de `X4_Choc`, dessinés pour l'éclair blanc.
- **Contrôle** : `EssaiOptions.cs`, voir [performances.md](performances.md). Pas essayés : le plein écran exclusif, le Mac, les volumes à l'oreille.
- **Sources** : réglages comparés à Diablo IV, Black Myth: Wukong, Cyberpunk 2077 et Baldur's Gate 3 (guides en ligne, consultés) ; recommandations d'accessibilité Xbox 117 et 118 (consultées). Skill `superpowers:brainstorming`.

### Racines et sceau de lune à la sortie du lac (aspect choisi le 2026-12-28, verdict en jeu attendu)
- **Choix** : racines pâles tressées autour d'un disque de pierre de lune, dont la phase montre la croissance de l'orc, parmi trois directions.
- **Fabrication** : `blender/acte1_bois/scripts/barrage.py` (pousse de `bois.py`), menu Orc > Acte 1 > « Barrage ». Les racines montent du sol, s'écartent du sceau et se croisent au-dessus en losanges. Lune : la vraie (NASA, `Rayon_Globe.png`), éclairée selon `_Phase`.
- **La coupe** : tout est tranché dans Blender par le plan de la lame, faces de cœur comprises. Fermé, on ne voit rien. Au coup, chaque morceau tombe dans le shader (`Acte1_Coupe.hlsl`), puis brûle en argent : aucun calcul au moment du coup.
- **Corrigé en route** : bois droits comme des rondins ; mur entier qui fondait dès que l'orc approchait, car sa boîte le contenait (le côté du mur où est la caméra décide maintenant) ; partie sombre du disque trop claire, phase illisible ; bois « pâle » deux fois trop clair une fois le sceau allumé. Mesurer la clarté moyenne de la même zone dans la maquette et dans le jeu (58 contre 123 avant, 76 après), l'œil s'habitue.

### Cœurs d'écorce du lac (aspect choisi le 2026-12-28, verdict en jeu attendu)
- **Choix** : un cœur d'écorce qui bat, pendu entre trois troncs, parmi trois dessins (poing de racines, cœur, cerf noyé). Le premier dessin avait des morceaux de verre et une tête de cerf : redessiné avant de le montrer.
- **Fabrication** : `blender/acte1_bois/scripts/coeur.py` (pousse de `bois.py`, coupe de `barrage.py`), menu Orc > Acte 1 > « Coeur ». Plaques et fissures dans une texture (`T_Acte1_Coeur` : pente, lumière, creux) : dans le maillage seul, elles étaient molles. Troncs poussés 2,3 fois trop grands puis réduits, pour garder les côtes d'un vrai arbre.
- **Corrigé contre la maquette, côte à côte** : silhouette en V, trop pointue ; écorce noire, éclaircie deux fois ; fissures trop larges et trop nombreuses, il en faut une grande au milieu et quelques fines ; troncs verts, lampe divisée par deux.
- **De loin** : la brume l'effaçait alors que c'est l'objectif. Un halo doux **derrière** lui le met à contre-jour, plus fort avec la distance, comme ses fissures.
- **Dégâts visibles (2026-12-29, verdict attendu)** : douze plaies au plus, chacune une direction vue du centre du cœur ; les plaques dont le milieu est à moins de 26° partent (`Ecorcher`). Racines déjà déchirées dans Blender, fermées à l'œil, ouvertes par le shader (`Pendre`), donc rien à calculer au coup. Le centre de chaque plaque et le point d'attache sont dans des UV en plus.
- **Corrigé en route** : éclats et éclairs qui cachaient les dégâts, réduits de moitié ; intérieur du cœur visible quand la caméra le touche.

### Idées de décor (2026-12-22, aucun choix fait)
- **Références** : dix images dessinées par GPT Sol via Copilot, à partir d'une capture du jeu. `../blender/decor_concept/index.html`, prompts dans `idees.json`.
- **À faire avant de modéliser** : attendre le choix de l'utilisateur.
