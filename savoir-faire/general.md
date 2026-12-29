# Savoir-faire : général

À lire avant tout travail sur un asset, puis le fichier du métier : [modèles](modeles.md), [animations](animations.md), [VFX](vfx.md), [sons](sons.md), [ambiance](ambiance.md), [interface](interface.md), [performances](performances.md). Le mode d'emploi est dans `AGENTS.md`.

Chemins : `../blender/` est le dossier de travail Blender, à côté de ce dépôt. `blender/` ici n'en est qu'une copie : modifier l'original, puis recopier.

## Règles demandées par l'utilisateur

| Règle | Vaut pour | Vient de |
|---|---|---|
| Style : fantasy 3D stylisé, proportions crédibles, matières détaillées. Ni cartoon, ni photo. L'orc est l'étalon : comparer chaque nouvel asset à lui, côte à côte. | tout visuel | recherche d'un monstre, essais « trop cartoon », 2026-12-22 |
| Chercher des références avant de créer : clips image par image, techniques sur internet, vraies captures, vraies matières. | tout asset | VFX du combo, course, cheveux, Écorcé |
| Se contrôler soi-même avant de montrer : chaque animation en grandes images, à intervalles réguliers, chaque changement seul puis tous ensemble. Lister les défauts, corriger, regarder encore. | tout visuel | lames en l'air du coup 1, visibles sur les planches de l'agent, 2026-12-22 |
| Montrer un avant/après avec le même cadrage et la même pose. L'utilisateur garde ou jette, retouche par retouche. | tout changement visible ou sonore | orc v2, combat démesuré |
| Pour un choix de forme ou de style, proposer d'abord (3 options, une recommandée) et attendre l'accord. | arme, monstre, son, décor, sort | lame de l'orc, sons ; pour les sorts, trois maquettes dessinées par sort, 2026-12-23 |
| Quand il demande d'autres idées, les faire vraiment différentes, pas des variantes de la même. | concepts | monstres, 2026-12-22 |
| Ne jamais écraser un ancien aperçu ni une ancienne version : nouveau nom à chaque fois. | tout | VFX du combo, 2026-12-21 |
| Aucun son sans que l'utilisateur le demande : le jeu démarre toujours muet, éditeur, app et essais compris. Seule la touche L, ou sa ligne dans le menu, remet le son ; ce choix n'est jamais gardé d'un lancement à l'autre. Ne pas remettre `AudioListener.volume` à 1 dans un script. Dans une copie lancée sans fenêtre, ajouter `EditorUtility.audioMasterMute = true`. | tout lancement du jeu, essai, capture ou mesure | deux éditeurs de test qui jouaient en même temps, puis « ne jamais mettre le son quand tu lances le jeu », 2026-12-24 |
| Les touches des sorts appartiennent au joueur : un nouveau sort entre dans `Raccourcis.cs` avec sa touche d'origine, jamais de touche lue en dur. | tout nouveau sort | demande de raccourcis à changer en jeu, 2026-12-24 |
| Interface discrète, le jeu reste immersif. Mais les sorts appris et leurs touches se voient tout le temps, d'une couleur quand ils sont prêts, d'une autre pendant la recharge. Le reste ne s'affiche que s'il manque (vie perdue) ou à la demande (Tab, Échap). | tout affichage par-dessus le jeu | « Le fil » choisi le 2026-12-26 ; « j'étais un peu perdu » sans les touches, 2026-12-28 |
| Une esquive faite à temps ne se fait jamais toucher, et ne doit pas en avoir l'air : un tir vise l'endroit où est le joueur, il ne le poursuit pas. | tout tir, toute attaque de monstre | « ça va un peu trop auto target », 2026-12-28 |
| Beaucoup de monstres. Les petits font la foule et rapportent très peu, les gros font avancer. La jauge ne se remplit pas vite. | acte 1, toute progression | premier essai du lac, 2026-12-28 |
| Les monstres sortent en continu, que le joueur tue ou non : fuir ne vide pas le lieu, ça le remplit. Quand il y a assez de monstres au corps à corps, les suivants sont des lanceurs qui restent à distance et ne leur barrent pas le passage. | toute foule, tout lieu de combat | « le joueur est là juste à courir en les évitant », 2026-12-29 |
| Un objet à détruire répond à chaque coup et montre ses dégâts : il bouge, il s'ouvre, des morceaux cassent et restent cassés. On sait d'un regard où on en est, sans barre de vie. | cœurs, racines, tout objectif, gros monstres | « je ne vois pas si vraiment je le tape », « est-ce que j'ai cassé une branche ou pas », 2026-12-29 |
| Un objectif ne disparaît jamais, même entre la caméra et l'orc. On ouvre seulement une fenêtre douce devant l'orc, pour qu'il se voie toujours. Il ne s'efface que si la caméra passe au travers. | cœurs, gros monstres, boss, tout ce qu'on frappe | « quand on se met derrière le cœur, le cœur disparaît », 2026-12-29 |
| Dans une scène de nuit bleue, un affichage reste sombre et sobre : bois charbon, gravures ambre. Le rouge vif et l'orange plein prennent toute l'image. | cartes, menus, barres, signes | cartes de sort « très rouges, ça ne va pas avec l'ambiance », 2026-12-29 |
| Le joueur a des raisons de se déplacer dans un lieu (objectifs), et un moyen de reprendre de la vie en se battant. | tout lieu de combat | premier essai du lac, 2026-12-28 |
| Atteindre un objectif provoque une riposte : des gros monstres surgissent autour, assez loin pour qu'on les voie se lever. | tout objectif de lieu | « un pop de gros mobs quand tue une racine », 2026-12-28 |
| Le joueur peut reculer la caméra très loin et voit toujours son personnage. | tout réglage de caméra, brume, décor | « reculer encore plus la caméra », 2026-12-28 |
| Le château est celui de géants : la porte reste immense face à l'orc, du début à la fin, même après le premier boss. Il commence minuscule et n'atteint jamais la taille d'un géant. | tailles de l'orc, des monstres, du décor, et leurs maquettes | « le personnage est beaucoup trop grand » devant la porte, 2026-12-28 |
| Les monstres gardent leur taille, seul l'orc grossit. Plus il est grand, plus il fait de dégâts. | tout monstre, tout combat | 2026-12-28 |
| Gagner des FPS sans perte visible de qualité. Chaque idée se juge avec un temps mesuré et une différence d'image. Liste à vérifier : [performances.md](performances.md). | tout shader, matière, effet, monstre, réglage de rendu | 2026-12-22 |
| Mode de jeu fluide : pas d'arrêt sur image, pas d'attente inutile avant de reprendre la main. | combat, animation, caméra | combo « saccadé », reprise après attaque |
| La fenêtre du jeu se redimensionne, et le jeu peut se mettre en plein écran. | tout jeu livré | « je ne peux pas changer la taille de la fenêtre », 2026-12-26 |
| La caméra ne bouge pas toute seule : ni zoom, ni hauteur, ni inclinaison selon le lieu, les murs, les arbres ou le temps. Référence : la caméra de `main`, effets des coups et des sorts compris. | caméra, tout nouveau lieu | « elle n'arrête pas de bouger tout seule », « on avait pas le problème sur main », 2026-12-26 |
| Devant un boss géant, le joueur garde la caméra de partout ailleurs : il la tourne, l'incline et la recule lui-même. Un cadrage imposé n'est qu'une option à côté, à comparer (touche C). | tout boss, tout lieu | « je voudrais pouvoir bouger la caméra comme avant », 2026-12-29 |
| Un boss enchaîne : peu de temps mort entre deux gestes, plusieurs sorts différents, et de plus en plus vite quand sa vie baisse. La lourdeur vient du poids de l'impact, pas de l'attente. | tout boss, tout gros monstre | « un peu lent vu qu'il ne fait pas beaucoup de sorts », 2026-12-29 |
| Un boss n'a pas de place sûre où rester. Le joueur est presque toujours au corps à corps : chaque sort, même le plus large, doit l'obliger à bouger là aussi, devant, derrière et entre les jambes, avec une annonce assez longue pour partir. Un abri ne sert qu'un moment. À vérifier sort par sort en mêlée, et avec un joueur de test qui colle dans le dos et frappe sans esquiver : il doit perdre. | tout boss, chaque sort | « on peut juste se mettre derrière et attaquer », « le moulinet en mêlée, y'a rien à faire », 2026-12-29 |
| Tous les sorts d'un boss se voient dans un combat normal : tirage sans remise, et le boss se donne lui-même la place ou la distance qu'il lui faut. Une condition de lieu trop stricte fait disparaître un sort sans que rien ne le signale. | tout boss | « je n'ai pas vu le sort Herse, ni Moulinet », 2026-12-29 |
| Un grand sort de boss laisse le temps de partir en courant depuis ses pieds : au moins 2,5 s entre le début de l'annonce et le premier coup, et la zone dangereuse se voit au sol dès le début. | tout boss, chaque grand sort | « on prend des dégâts direct en mêlée, on n'a pas vraiment le temps de partir », 2026-12-29 |
| Le geste d'un boss géant doit se lire depuis ses pieds, par le geste lui-même : il se fige armé, le sol montre la zone, le premier tour est lent. Ne pas toucher à la caméra pour ça. | tout boss plus grand que l'écran | « quand il fait le moulinet, on a du mal à voir l'animation », « ne pas toucher à la caméra », 2026-12-30 |
| L'éclat qui finit un sort de lumière frappe tout autour, même loin. Un seul abri, logique et visible : ce qui arrête la lumière, ici ses propres armes. | sort de zone de boss | « il faudrait qu'elle soit tout autour de lui, même à distance ; le seul moyen d'y échapper, c'est d'être derrière ses armes », 2026-12-29 |
| Échap met le jeu en pause et ouvre les options ; il ne quitte jamais le jeu d'un coup. Menu discret et sobre : un bandeau sombre à droite, le jeu reste visible à côté. | tout menu, tout écran posé sur le jeu | choix du « voile » parmi cinq maquettes, 2026-12-26 |

## Règles posées par les agents, non contestées

| Règle | Pourquoi |
|---|---|
| Juger tout effet et tout modèle depuis la caméra du jeu : dans le dos de l'orc, 16° de plongée, 9 m. | Les premiers VFX étaient dessinés pour la caméra de la vidéo (32°, plus loin, de face) : en jeu, arcs vus par la tranche et cratère caché par l'orc. |
| Cyan réservé aux monstres et aux follets, rouge orangé réservé à la lame. Pas de torches. | Sinon les coups perdent leur force. |
| Un changement doit rester réversible tant qu'il n'est pas validé : sauvegarde de l'ancienne version, script de bascule ou interrupteur. | Les choix se font après essai en jeu. |
| Tout réglage du joueur entre dans la table de `Options.cs`, avec sa valeur d'origine : il s'affiche, se garde et se remet à zéro sans autre code. Très élevé = l'image de référence. | Un réglage ajouté ailleurs échapperait au menu, à la sauvegarde et aux bancs, qui partent des valeurs d'origine (`Options.Essai`). |
| Ce qui se dessine à chaque image par `Graphics.Render…` s'ajoute à `Arene.Redessiner`. | La pause arrête tous les `Update` : l'objet disparaîtrait de l'image arrêtée. |
| Textures et sons : CC0 ou domaine public seulement, source et licence notées dans la recette. | Le dépôt GitHub est public. |

## Skills Unity installés (2026-12-24)

Dix skills officiels de `Unity-Technologies/skills` (Unity Companion License), au niveau du projet dans `.agents/skills` (liens dans `.claude/skills`), versions figées dans `skills-lock.json` : `light-scene`, `urp-postprocessing`, `validate-urp-render-graph-renderer-feature`, `route-audio-to-mixer-groups`, `optimize-audio`, `fix-3d-physics-collisions`, `initialize-ai-navigation`, `analyze-profiler-captures`, `project-auditor-fixes`, `unity-cli`. Écartés : 2D, XR, achats intégrés, multijoueur, Web. Utilisés : `analyze-profiler-captures` et `unity-cli`, pour les mesures du 2026-12-25 : noter dans la recette ceux qui servent vraiment. `unity-cli` installe la CLI par `curl https://unity.com/install.sh | bash` : demander avant.

## Pièges constatés

- Un contrôle trop parfait est suspect : vérifier qu'il échoue sur une version connue mauvaise.
- Un défaut vu dans un essai peut venir de l'essai. Figer l'image et couper un élément à la fois avant de corriger le jeu : une nappe blanche à 0,75 m venait de huit monstres pas encore nés, posés par l'essai dans l'orc.
- L'agent n'entend pas les sons et ne voit pas une vidéo en mouvement : le dire, l'œil et l'oreille de l'utilisateur décident.
- Un prefab fabriqué pendant que le jeu tourne est enregistré avec son script éteint : la créature existe, mais ne vit jamais. Quitter le jeu avant de lancer un menu Orc.
- Après un nouvel export FBX, Unity garde les anciennes longueurs de clips tant que le menu Orc > « 1 bis Modele » puis « 4 Scene » n'est pas relancé.
- Modifier la scène ouverte sur le disque affiche une boîte qui bloque l'éditeur. Enregistrer `Arene.unity` depuis l'éditeur ajoute environ 150 lignes de lumière sans rapport : modifier le texte du fichier, puis rouvrir.
- Sous Windows, les liens de `.claude/skills` arrivent comme de petits fichiers texte et les skills ne se chargent pas : lire directement `.agents/skills/<nom>/SKILL.md`.
- Un seul agent à la fois pilote l'éditeur Unity ; les autres travaillent sur une copie isolée du projet.
- GitHub refuse les fichiers de plus de 100 Mo. `sol.py` recrée une normale du sol trop lourde.
- Blender en ligne de commande : ne pas appeler `read_factory_settings`, qui désinstalle les bibliothèques Python des extensions. Supprimer les objets de la scène à la place.
- Unity en ligne de commande sous Windows : Unity Hub doit être ouvert, sinon « No valid Unity Editor license ». Un build retouche les fins de ligne de `PC_RPAsset`, `GraphicsSettings` et `MultiplayerManager` : ne pas les commiter.
