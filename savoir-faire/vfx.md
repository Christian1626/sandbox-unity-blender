# Savoir-faire : VFX

Coups, traînées, impacts. Lire d'abord [general.md](general.md).

Réglages détaillés (palette, couches, chronologie, pièges Blender) : skill `vfx-combat-lostark`, dans `../blender/.claude/skills/`. Ce fichier n'ajoute que ce qui n'y est pas.

## Règles demandées par l'utilisateur

| Règle | Vaut pour | Vient de |
|---|---|---|
| Des effets très riches, façon Lost Ark : particules, shaders, lumières, plusieurs couches. Un dégradé lisse ou un aplat est trop pauvre. | tous les effets de combat | combo, 2026-12-21 |
| Aller voir les techniques sur internet et regarder les clips de référence image par image, avant de dessiner. [gamevfxdb](https://gamevfxdb.com/) d'abord : les clips y sont classés par jeu et par sort. | tout nouvel effet | combo, 2026-12-21 ; salve de l'orc, 2026-12-24 |
| Rien qui flotte en l'air sans raison : l'effet reste attaché à la lame ou au sol. | tous les coups | combat démesuré v1, 2026-12-22 |
| Pas de marque au sol sous le coup 2 (cercle de lave, rayures noires). | coup 2 | refusée le 2026-12-22 |
| Les dégâts suivent les effets : ce que le croissant, l'explosion ou la faille touchent meurt. | attaques à effet étendu | combat démesuré, 2026-12-22 |
| La lame ne traverse jamais un monstre sans le toucher : la zone de touche suit la taille visible de l'arme et du corps. | tout combat | 2026-12-22 |
| Un coup sur un très grand corps doit s'arrêter dedans : la touche part à l'instant et au point où la lame rencontre la surface, la lame est freinée, le membre frappé recule, une entaille reste. Tout ce que la lame peut croiser répond, bloc et chaîne compris. Une touche comptée à distance donne l'impression de passer au travers. | boss, gros monstres, tout ce qui est plus grand que l'orc | « on a l'impression que nos attaques passent à travers », 2026-12-29 |
| Quand la lame touche le sol, on doit le sentir : traînée, étincelles, poussière. | armes traînées | course, 2026-12-22 |
| Se déplacer dans la brume laisse un effet visible. | personnages et monstres | sillage, 2026-12-22 |
| Un effet au sol creuse le sol : vraie profondeur, parois de pierre, dalles cassées. Une image posée à plat fait « low quality ». | fissures, cratères, impacts au sol | failles de lave, 2026-12-23 |
| La lave reste bien lumineuse, vue de la caméra du jeu. | lave, braises, sol en feu | failles de lave, 2026-12-23 |
| Des bords nets, sans crénelage. | découpes et effets au sol | failles de lave, 2026-12-23 |
| Un sort qui touche un monstre doit marcher et se lire sur des monstres très différents : partir de leur corps et de leurs couleurs, jamais d'une matière qu'un seul possède. À vérifier avant de dessiner des propositions. | interruption, marques, étourdissement, mises à mort | crâne coincé dans la gueule, propre à l'Écorcé, 2026-12-23 ; écorce arrachée par le Cri : « il faut que ça marche sur toute créature », 2026-12-29 |
| Un sort qui monte en puissance commence banal (la lame, sa traînée, un peu de poussière) et finit énorme. L'écart entre les deux fait l'effet. | tout sort tenu ou chargé, tout effet qui grandit | tornade de l'orc : « au début c'est un truc passique et après c'est énorme et wtf », 2026-12-24 |
| Entre le début banal et la fin énorme, une vraie étape de transition qu'on a le temps de voir (ici, l'épée en feu). Mieux vaut un sort plus long qu'un saut trop rapide. | tout sort qui monte en puissance | tornade : « il manque une transition avec l'épée en feu », 2026-12-24 |
| La forme grandiose d'un sort se gagne. Au premier niveau, le joueur reçoit la petite forme, avec un nom qui le dit (Tourbillon I, Tourbillon II, puis Tornade III). Cette petite forme dure quand même assez pour servir : 3,5 s pour le Tourbillon I, 2 s étaient trop courtes. | tout sort appris pendant une partie | tornade reçue entière dès la première carte : « je pensais que c'était plutôt le troisième niveau du tourbillon », 2026-12-28 ; « il ne dure pas assez longtemps », 2026-12-29 |
| Un sort de défense doit rendre le personnage visiblement plus costaud : silhouette plus large et plus massive, plaques épaisses, pose et pas plus lourds, coups encaissés qui se voient. Des flammes posées sur le même corps disent « il brûle », pas « il est blindé ». | armures, boucliers, transformations | armure de feu : « trop basique, on a pas vraiment l'impression qu'il est plus costaud », 2026-12-24 |
| Une matière posée sur l'orc a le même niveau de détail que lui : vraie texture scannée, relief sculpté, arêtes ébréchées, fissures, strates. Des faces plates avec un bruit calculé et un dégradé de lave font « cheap ». | blocs, plaques, débris, dalles, tout objet solide d'un sort | colosse de basalte v1 : « améliorer les détails et texture ça fait cheap », 2026-12-24 |
| L'orc est dans l'effet, c'est son geste qui le fabrique. Garder une ouverture côté caméra pour qu'on le voie dedans. | tout effet plus grand que le personnage | tornade : « vraiment lui dans la tournade », 2026-12-24 |
| Une lame de feu lancée doit trancher : fine, presque à plat, bord net. La grandeur vient de la largeur et de la vitesse, pas de la hauteur. | croissants, lames d'énergie, coups à distance | salve de l'orc : « moins de hauteur, plus tranchant », 2026-12-24 |
| Fin et tranchant ne veut pas dire nu. Une bande dégradée avec un fil blanc et des étincelles est trop basique : il faut un dessin propre au sort et plusieurs couches qui vivent (matière, lambeaux, sillage, sol, impacts). Affiner un sort ne doit pas lui faire perdre son côté grandiose. | lames, traînées, projectiles | salve de l'orc, version 2 : « beaucoup trop basique », 2026-12-24 |
| Une lame de feu doit vivre en elle-même : des brins qui courent le long du fil, des éclats, une lumière qui passe, des tailles inégales. Une forme fixe découpée en dents régulières manque de peps, même noire et veinée. | lames, croissants, projectiles | salve de l'orc, version 3 : « trop basique, elle manque de peps », 2026-12-24 |
| Pas un tourbillon de plus : beaucoup d'effets tournent déjà (coup 2, tornade). Chercher une ligne droite, des angles ou une chute. | nouveaux sorts de l'orc | lancer d'épée, 2026-12-24 |
| Chaque arme a sa magie. Le feu et la lave sont à l'épée : le fouet de perles prend un autre style de magie, reconnaissable au premier coup d'œil. | fouet de perles, toute seconde arme | sort du collier : « unique et différent de l'épée », « pas faire du feu, mais un autre style de magie », 2026-12-24 |
| Un sort lancé en boucle reste stylé mais petit : une aura courte autour du personnage touché, jamais un effet qui remplit l'écran. | soins et sorts sans temps de recharge | soin de la Veuve de lune, cinq versions grandioses jugées trop grandes, 2026-12-24 |
| Un rayon n'est pas un tube : à largeur constante la perspective en fait un cône aux bords tirés à la règle. L'élargir en avançant, faire vivre sa surface, déchirer ses bords, laisser des volutes s'en détacher | rayon, jet, souffle, tout effet long vu de dos | rayon de la Veuve, 2026-12-24 |
| Un astre ou un objet invoqué est un vrai volume : bombé, éclairé de côté avec une part d'ombre, relief qui change la silhouette, et il bouge en profondeur. Un disque de face, même avec des cratères dessinés, fait « juste une image ». | lune du rayon, sceaux, boucliers, portails | 2026-12-24 |
| Un sort s'affiche en entier partout où l'on peut aller, pas seulement là où la partie commence. L'essayer dans au moins un lieu loin du départ et sous plusieurs angles. | tous les sorts, tous les effets | salve : « des fois ça bug, le VFX est tout cassé », 2026-12-26 |

## Pièges constatés

- **Vu de dos, les rubans pointus se lisent comme des lames.** Rubans tournés vers la caméra, courts, bas, un seul élément principal par coup.
- **Couches anciennes** : cacher celles qu'une nouvelle remplace (`Effet.Taire`), sinon il reste des bouts d'arc coupés.
- **Défauts typiques à chercher en grand** : traînée qui survit au coup, losanges blancs près de la caméra, lame jaune et plate, éclairs qui visent le vide, pics de pierre en forme de lames.
- **Monter l'intensité ne rend pas l'effet plus fort** : tout vire au blanc.
- **Zone de touche** : elle faisait 34 cm de rayon et 1,95 m de haut, pour un monstre de 2,6 m. Passée à 60 cm et 2,5 m. Mesurer les contacts visibles ratés, coup par coup.
- **Première apparition** : un effet ou un monstre compilé au premier usage fige le jeu 1,5 à 2 s. Le préparer au démarrage (`Ecorce.Preparer`).
- **Relief au sol, vu à 16°** : des dalles trop hautes ou une faille étroite cachent la lave. Faille large, lave haute, bords bas.
- **Dents sur les bords d'un relief creusé** : avancer d'un texel au plus par pas, et ne pas dériver (`ddx`) une position déjà creusée.
- **Dent de scie, frange, plumes** : un sillage coupé en mèches de même longueur ressemble à des plumes ou à un rideau. Une grande variation lente (quelques langues longues, des trous) par-dessus la fine.
- **Flammes couleur olive** : de la suie à demi transparente posée sur une flamme dorée. Les nappes superposées doivent refroidir au même endroit.
- **Halo posé sur une lame noire** : il la brunit. Le dessiner derrière elle, et garder le noir tout à fait opaque.
- **Éclats en losanges alignés** : ils font bijou. Des épines longues, courbes et inégales, qui dépassent du fil.
- **Étincelles lancées vers l'avant** : vues de dos, elles deviennent des aiguilles verticales. Les lancer le long du fil.
- **Lueur uniforme dans un creux** : sur une paroi raide elle fait un aplat à bord droit, avec des dents. La casser avec le grain de la pierre, l'affaiblir sur les parois, et lire la pente plus large à cet endroit.
- **Lave en filet de girafe** : un Voronoï régulier se voit. Tordre le motif et faire varier la largeur des veines.
- **Une couche présente dans le code peut être invisible** : figer l'effet, cacher une couche à la fois et mesurer les pixels qui changent, vue du jeu (`Essai`, séquence `rayon_audit`). Mettre un témoin qui ne cache rien au début et à la fin : s'ils diffèrent, la scène n'est pas figée et la mesure ne vaut rien.
- **Débris noirs sur noir** : la matière standard d'URP ne reçoit pas la lumière des sorts. Prendre `Orc/Solide`.
- **Étincelles fines** : sous deux pixels de large elles se cassent en pointillés. Fixer une taille minimale à l'écran, puis varier leur force et les éteindre par la transparence.
- **Globe qui reste plat** : éclairé de face, son relief disparaît. Lumière rasante sur le côté vu, part d'ombre franche, liseré du rayon derrière. Les vrais cratères de la Lune sont trop petits à l'écran : en ajouter de grands sur la face que voit la caméra, fonds à peine plus sombres, sinon on obtient un gruyère ou un crâne.
- **Effet qui disparaît loin du départ** : Unity ne dessine pas un objet dont la boîte est hors champ. Un shader ou des os qui placent la forme dans le monde ne bougent pas cette boîte : la faire suivre à chaque image (`transform.position`, `localBounds` ou `mesh.bounds`). Contrôle : `Essai`, séquence `loin`, à compléter à chaque nouveau sort.
- **Effet lancé en avance** (étincelles avant le départ de la lame) : l'éteindre si le geste est coupé avant.
- **Touches testées sans fenêtre** : Unity coupe clavier et souris. `InputSystem.EnableDevice` sur les deux, et une touche connue comme témoin (`Essai`, séquence `rayon_reel`).
- **Étincelles qui fuient dans l'axe du regard** : ce ne sont plus que des points. Autour d'un rayon vu de dos, dessiner les rubans dans le shader.

- **Flammes en boules** : des particules seules font des points. Pour un mur ou une traînée, un rideau continu (`Rideau.cs`), avec un bruit lu dans l'espace du monde.
- **Rideau vu par la tranche** : dans le dos de l'orc, une traînée de feu devient deux traits. Ajouter des tranches en travers, toutes différentes.
- **Anneau « au compas »** : faire onduler le rayon par un bruit, et ronger le pied des flammes.
- **Lumière dans la brume** : une petite valeur suffit. Trop forte, elle teinte toute la nuit en violet, et l'ambiance est validée.
- **Colonne de feu sans torsion** : elle se lit comme un feu de camp. Pour une tornade, tordre des cordes de matière autour de l'axe, plus vite en bas, et resserrer un col.
- **Lampe placée dans le corps d'un personnage** : elle l'aplatit en silhouette rouge. La mettre derrière lui.
- **Feu jaune qu'on assombrit** : il vire à la moutarde. Baisser la température lue dans la palette, pas la couleur.
- **Lame qui reste au sol malgré la pose** : `Traine.Relever` la repose par terre en dehors des coups. Tout nouveau geste doit s'y déclarer (`geste`).
- **Volume plein écran** : le calculer à demi-taille puis l'agrandir. La trame des rayons disparaît et le coût baisse.
- **Filaments enroulés en chevrons ou en arêtes de poisson** : lire le bruit dans le repère de la spirale (en travers, puis le long du fil), jamais en hauteur et en angle séparés.
- **Brume enroulée sans fin** : elle se plie en rideaux verticaux de plus en plus fins. Borner l'angle, l'enroulement ralentit.
- **Sol éclairé en rouge sous une brume bleue** : l'ajout donne du violet. Multiplier la couleur de la brume au lieu d'y ajouter du feu.
- **Flou de choc sur une grande surface de feu** : le jaune se mélange au rouge en moutarde. Le diviser par deux quand l'effet remplit l'écran.
- **Pierre qui a l'air de glace** : le liseré de lune couvre des faces plates entières, la roche vire au bleu clair. Le baisser (0,22 au lieu de 0,8) et éteindre le brillant.
- **Armure de blocs qui ressemble à des galets ou à des écailles** : peu de blocs, gros, de tailles très inégales, faces plates et arêtes biseautées. La lave au fond des joints, jamais sur la face.
- **Lampe chaude au-dessus d'une pierre sombre** : elle la peint en orange. La placer basse et derrière.
- **Pierre chaude qui refroidit en rose saumon** : un rouge ajouté sur une pierre claire, sous une lune bleue. Faire tomber la lueur au carré, et la garder près de la lave.
- **Roche sculptée qui devient du bruit vue de loin** : beaucoup de petits morceaux, d'éclats et de fissures. Garder un ou deux grands plans par bloc et des joints fins ; le détail reste dans le relief cuit.
- **Cailloux en dés à 20 faces dans un sort** : `Sortileges()` lisait la forme brute de `fx.json`. Les formes sculptées de `roches.json` doivent la remplacer, comme dans `Demesure`.
- **Commentaire `//` au milieu d'une longue ligne** : il avale la suite sans erreur. Le choc du surf en est mort pendant une version.
- **Effet réutilisé qui garde la taille de sa dernière sortie** : remettre l'échelle à chaque lancer.
- **Or qui vire au citron** : les deux faces d'une étincelle s'ajoutent. Baisser sa force, et garder un vert à 40 % du rouge en couleurs linéaires.
- **Sort d'un orc qui change de taille** : le calculer en mètres d'un orc adulte, bruit compris, et ne passer au monde qu'à la fin (`Sorts.Ech`, `_SortT` ; `Orc.Taille`, `_OrcT` pour le corps). Taille prise au départ du sort, gardée jusqu'au bout. Le monstre garde ses propres longueurs dans les zones de touche. Preuve : même image qu'avant à la taille 1, même image en petit à 0,75 m.
- **Écran entier en traînées floues** : l'onde de choc (`Arene.Percuter`) partait d'un point hors champ ; plus son centre est loin, plus les traînées sont longues. Elle s'éteint maintenant hors de l'écran.
- **Esquive mordue quand même** : un monstre qui bondit suivait sa cible jusqu'au décollage. Figer la visée au début de la préparation, puis compter les touches, immobile puis en marchant (`Essai`, séquence `lac_os_rodeur`).
- **Monstres tués d'affilée qui figent l'image** : une coupe prend environ 10 ms. La calculer sur un autre fil juste avant, pose tenue, et remplir les listes au chargement.

## Recettes

### Combo de trois coups, version Blender (validé le 2026-12-22)
- **Skills** : `vfx-fx`, `geometry-nodes`, `materials`, `compositing`, `camera-cinematography` (demandés par le prompt) ; `vfx-stylise-blender-godot` chargé pour préparer le prompt.
- **Références** : trois clips Lost Ark donnés par l'utilisateur (Berserker Whirlwind et Crime Hazard, Slayer Final Blow), [gamevfxdb](https://gamevfxdb.com/clip/mm6Xog) et onze pages web. Ce qui a été pris de chacune : `references/sources.md` du skill.
- **Prompt réutilisable** : `blender/prompt_vfx_combo.md`.
- **Fabrication** : `../blender/orc_blademaster_opus_vfx/scripts/` (`effets.py`, `shaders.py`, `noeuds.py`). Pour un nouvel effet, repartir de là.
- **Refusé** : arcs en aplats, arrêts sur image à l'impact.

### Passage du combo dans Unity (commit `794bc3d`)
- **Skills** : `unity-export` ; `vfx-combat-lostark` consulté.
- **Fabrication** : `../blender/orc_blademaster_opus_unity/scripts/fx.py` écrit `fx.json`, `Construire.cs` en fait des prefabs. Aucune simulation : tout dépend de V, l'image de la vidéo (30 par seconde), donc pose, lame, son et effets restent calés.

### Combat démesuré (validé le 2026-12-22, commit `7eed263`)
- **Skills** : `vfx-combat-lostark`.
- **Références** : les mêmes clips Lost Ark, comparés aux captures du jeu.
- **Gardé** : croissant volant au ras du sol, double anneau de feu, charge (nuit assombrie, sol fissuré), explosion, faille avec geysers, monstres soufflés, caméra qui recule et bref ralenti, sons graves.
- **Fabrication** : `Assets/Orc/Scripts/Editor/Demesure.cs`, menu Orc > « 6 Demesure ». Met à jour `Combo.asset` sans toucher à la scène.
- **Refusé ou retiré** : croissants qui montaient dans le ciel, lame de feu géante, éclairs et boules de feu de la charge, marque au sol du coup 2.
- **Méthode de validation** : un interrupteur par retouche pendant l'essai, une page avant/après, puis retrait des interrupteurs.

### Lame traînée au sol (validée le 2026-12-22, commit `722ea97`)
- **Références** : image de Lost Ark donnée par l'utilisateur, personnage qui court avec sa lame à plat derrière lui.
- **Fabrication** : `Traine.cs` et `Traine.shader`. Sillon chaud qui refroidit, étincelles, éclats, poussière et lumière au point le plus bas de la lame.
- **Ce qui marche** : tout dépend de la vitesse réelle de la lame. Discret en marche, fort en course, arc de braise dans un virage.

### Mort d'un Écorcé (commit `a6c652b`)
- **Fabrication** : `Decoupe.cs` tranche le corps là où passe la lame, bras coupés à part, puis tout brûle en braises (`Ecorce.Mourir`, `Trancher`).

### Failles de lave creusées dans le sol (validées le 2026-12-23)
- **Skills** : aucun skill de VFX chargé.
- **Références** : [lave de Nature Manufacture](https://80.lv/articles/making-lava-for-games/) (croûte sombre, lueur dans les creux, roches réchauffées), [fissures à la Kingdom Hearts III](https://realtimevfx.com/t/how-would-you-do-this-vfx/2735) (parallaxe, refermer au lieu de fondre), [Diablo IV](https://news.blizzard.com/en-us/diablo4/23746639/diablo-iv-quarterly-updatedecember-2021) (effets éclairés par le décor), [impact au sol de Jenny Liu](https://80.lv/articles/powerful-impact-vfx-with-destruction-in-unreal-engine-5) (débris).
- **Fabrication** : `Editor/Crevasses.cs` cuit la carte de hauteur (cellules cassées, dalles soulevées) dans `Crevasse_Haut.asset` et `Crevasse_Champs.asset`. `Sol.shader` descend dedans, `Crevasse.hlsl` donne la chaleur et la lueur sur la pierre, `Crevasse.cs` anime. Menu Orc > « 6 Demesure ».
- **Blocs** : `blender/orc_blademaster_opus_unity/scripts/roches.py`, huit morceaux de dalle et un caillou. Script écrit sur le PC Windows : à recopier dans le dossier `../blender/` d'origine.
- **Remplacé** : fissures, lave et suie à plat, pics et dalles à facettes du troisième coup.
- **Essais écartés** : lave en filet régulier ; lave trop sombre et parois couleur liège ; faille étroite, invisible depuis la caméra du jeu.
- **Limites** : deux failles ouvertes au plus ; le tracé ne suit pas les joints des dalles ; pierre des blocs un peu floue de très près ; la charge garde ses fissures à plat.
- **Coût** : environ +1 à 2 ms par image en 1080p, faille ouverte, sur RX 6950 XT (même passage, avant et après fermeture, un autre jeu tournait).

### La salve, trois croissants de feu (choisie le 2026-12-24)
- **Skills** : `vfx-combat-lostark`.
- **Références** : clips Lost Ark de gamevfxdb, étudiés image par image : [Berserker](https://gamevfxdb.com/clip/t4kdme) (traits de pinceau rouges et noirs, sol qui reste en braise), [Blade](https://gamevfxdb.com/clip/O0LLe0) (brins serrés, halo, noir derrière), [Ragna Break](https://gamevfxdb.com/clip/bpU6iJ), [Flash Slash](https://gamevfxdb.com/clip/6q9OAv) (étoile qui court sur l'arc).
- **Fabrication** : `Salve.cs`, `SalveLame.shader`, `Salve.hlsl`, `Editor/Salves.cs` (menu Orc > « 8 Salve »). Geste : `salve.py` puis `salve_fbx.py`.
- **Ce qui marche** : la lame n'est pas une forme, ce sont quatre coups de pinceau qui repassent toutes les 0,44 s, chacun différent, plus des brins et deux étoiles qui filent sur le fil. Le sillage reste fixé au sol et passe du blanc au rouge puis au noir.
- **Refusé** : vague de 3 m de haut, bande dégradée à fil blanc, lame noire à dents régulières.
- **Méthode de validation** : après trois refus, trois lames différentes jouables dans le jeu, la touche du sort passant à la suivante. Choix fait en un message.
- **Coût** : 17 à 21 ms par image pendant le sort, contre 12 à 13 au repos (1080p, dix monstres, Mac chargé par d'autres programmes).

### Le lien, fouet de perles (demandé le 2026-12-24, sons dans [sons.md](sons.md))
- **Skills** : aucun skill de VFX chargé. Sources de `vfx-combat-lostark` consultées.
- **Références** : [City of Brass](https://www.gamedeveloper.com/design/how-a-whip-came-to-define-i-city-of-brass-i-combat) (le fouet déplace et sonne, l'épée tue), [claquement d'un fouet](https://www.scientificamerican.com/article/true-cause-of-whips-crack) (une boucle court de la main à la pointe et accélère). Lues en texte, aucun clip étudié.
- **Fabrication** : `Lien.cs`, `Lien.shader`, `Editor/Liens.cs` (menu Orc > « 10 Lien »). Perle et collier pris sur le modèle de l'orc, collier caché à son cou tant que le fouet est sorti. Troisième palette, l'or, dans `Palette.hlsl`.
- **Ce qui marche** : un saut de fil de plus en plus rapide, des monstres qui penchent et traînent au sol, des morts en chaîne qui montent en puissance avec un court ralenti sur la dernière, une attaque possible pendant la traction.
- **Corrigé à l'audit** : main ouverte et perles sorties de l'avant-bras, morts en chaîne brûlées au blanc, caméra trop secouée.
- **Écarté** : perles géantes, collier géant, fouet de feu.
- **Coût** : pire image à 27 ms pendant le sort, contre 45 avant l'audit ; 95 % sous 20 ms (1080p, éditeur, dix monstres, Mac chargé par d'autres programmes).

### Colosse de basalte, armure de l'orc (seconde version, 2026-12-24)
- **Skills** : `vfx-combat-lostark`.
- **Références** : [roches d'Alen Vejzovic](https://80.lv/articles/alen-vejzovic-howp-to-build-3d-rocks) et [roches de Paragon](https://80.lv/articles/paragon-rock-workflow-lv-80-tutorial/) (grands plans d'abord, relief pris sur un scan, éclats en dernier), [démon de feu stylisé](https://80.lv/articles/sculpting-and-texturing-a-stylized-fire-demon), [lave de Nature Manufacture](https://80.lv/articles/making-lava-for-games/).
- **Textures** : [dark_rock_02](https://polyhaven.com/a/dark_rock_02) (relief et couleur) et [seaside_rock](https://polyhaven.com/a/seaside_rock) (grain fin), Poly Haven, CC0. Les télécharger dans `../blender/orc_blademaster_opus_unity/ref/` pour relancer le script.
- **Fabrication** : `colosse.py` taille 97 blocs sur le corps au repos, les sculpte à 4 mm, les allège (5,6 millions de triangles à 83 000) et cuit couleur, relief et creux. Environ 70 s ; `couleur` en dernier argument ne refait que les couleurs. `Colosse.cs` anime, un os par bloc. Menu Orc > « 7 Sorts ».
- **Ce qui marche** : la silhouette change vraiment (15 % plus grand, épaules larges), le sol casse à chaque pas, la lave seulement au fond des joints.
- **Refusé** : peau de feu sur le même corps (« trop basique ») ; blocs lisses à bruit calculé (« ça fait cheap »). Écarté avant d'être montré : beaucoup de petits morceaux et de fissures.
- **Sons** : encore empruntés aux autres sorts.
- **Coût** : 13 à 17 ms par image en 1080p, contre 12,8 pour les blocs lisses ; 28 ms avec 60 monstres, comme avant (Mac chargé par d'autres programmes).

### Sorts en trois niveaux (demandés le 2026-12-28, verdict en jeu attendu)
- **Principe** : aucun nouvel effet. Un sort déjà construit en montée se coupe à une étape plus tôt : la fin de chaque niveau est une borne de temps (`Tornade.BUTE`, `Salve.FINS`, `Acier.Bute`). `Partie.Palier(i)` donne 1 à 3, et toujours 3 en jeu libre.
- **Recharge** : 45 %, 70 % puis 100 % du temps pour la Tornade, la Salve et l'Acier. Un petit sort revient plus vite.
- **Corrigé en route** : à 0,75 m, la tornade géante arrêtait les monstres à 2,2 m alors que la lame touche à 1,3 m ; la distance suit la taille de l'orc. À l'inverse, le saut du Lien d'un monstre à l'autre ne doit pas rétrécir : les monstres gardent leur taille.
- **Essais** : `lac_niv_<sort>_<niveau>`, avec 4 pour des gros autour et 5 pour des gros seuls, 6 pour des gros dont la moitié affaiblis.

### Cri en trois rangs (demandé le 2026-12-29, verdict en jeu attendu)
- **Skills** : aucun nouveau. Choix de l'utilisateur sur dessins : le souffle arrache la créature en morceaux de sa propre matière.
- **Fabrication** : `Sorts.Crier` et `Detoner`, `Ecorce.Taire`, `Embraser`, `Dechirer`. Les morceaux sont faits par la carte graphique (`_ECLATE` dans `Solide.shader`) : le corps est découpé en cellules tordues par le bruit, chacune part et tourne sur elle-même. Aucune coupe de maillage, et n'importe quel corps convient.
- **Ce qui marche** : un corps en feu est noir avec des braises dans ses fissures (`Incandescence`, pas `Pal`) ; un seul mur de flammes continu autour de l'orc ; la flamme froide des lanceurs soufflée, qui revient à la fin du silence ; des morts étalées sur 2 s.
- **Écarté avant d'être montré** : peau jaune citron couverte de taches ; petites flammes séparées autour de l'orc, comme des bougies ; morceaux trop fins et trop clairs, un nuage de confettis ; cadavre qui reprend sa couleur d'origine en tombant.
- **Piège** : la première déflagration figeait le jeu 409 ms, le temps de préparer son programme. Toute nouvelle variante de shader se dessine une fois dans `Ecorce.Preparer`, et un matériau de `Resources` la garde dans l'appli.
- **Coût** : 80 monstres en 1080p, 1 à 5 ms de plus par image pendant 2,5 s ; pire image 32 ms pour la déflagration, 43 ms pour le feu.
- **Sons** : empruntés (`Embraser`, `FrapperSol`).

### Voile de soin de la Veuve (validé le 2026-12-24)
- **Skills** : aucun skill de VFX chargé.
- **Fabrication** : `Voile.cs`, `Voile.shader` (bande de dentelle qui s'enroule), `VoilePeau.shader` (plaies d'or qui se referment sur le corps), `Editor/Soins.cs`, menu Orc > « 8 Soin ». Dentelle dessinée par `../blender/veuve_de_lune/sorts/dentelle.py`. Touche H, à l'essai : ne rend pas encore de vie.
- **Ce qui marche** : la bande serre d'un coup au moment du soin, ses bouts traînent et claquent, elle suit le corps quand il se baisse, et change de sens à chaque soin.
- **Refusé** : cinq versions grandioses, trop grandes pour un sort lancé en boucle. **Écarté** : croissants en orbite, couture d'or, phalènes, gouttes d'argent.
- **Coût** : +1,4 ms en médiane, +2,1 ms lancé toutes les 0,5 s. Pas optimisé. Pas encore de son.

### Rayon de la Veuve, Pleine lune (validé le 2026-12-24)
- **Skills** : aucun skill de VFX chargé.
- **Sources** : [cartes de la Lune de la NASA](https://svs.gsfc.nasa.gov/4720) (domaine public), couleur et relief.
- **Fabrication** : `Rayon.cs` (horloge : tir à 0,62 s, fin à 2,80 s), `Rayon.shader` (rayon, rubans, halo, anneaux), `Editor/Globe.cs` (globe de 40 plaques et cœur), `LunePierre.shader` (assemblage, fissures, chute), `Sillon.shader` et `Sol.shader` (sol labouré), `Editor/Veuves.cs`, menu Orc > « 9 Veuve ». Texture du globe : `../blender/veuve_de_lune/modele/scripts/globe_texture.py`, qui ajoute de grands cratères.
- **Contrôle** : `Essai`, séquences `rayon`, `rayon_cote`, `rayon_jeu` (combat), `rayon_audit` (une couche cachée à la fois), `rayon_reel` (vraies touches).
- **Refusé** : tube droit, « trop conique » ; lune en disque gravé, « juste une image ». **Écarté** pour le globe : plaques régulières (ballon de foot), cratères en étoile, lumière de face (relief perdu), fonds de cratère noirs (crâne).
- **Coût** : combat entier à 12,4 ms par image avec le globe, 12,2 avant. Parois du sillon corrigées ensuite : à remesurer, machine au calme.
