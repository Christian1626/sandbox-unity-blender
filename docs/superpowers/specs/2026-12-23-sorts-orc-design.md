# Sorts de l'orc : conception

Date : 2026-12-23. Statut : idées choisies par l'utilisateur, réalisation à valider en jeu.

## But

L'orc est le tank : attirer les monstres, tenir, puis faire mal, sans jamais s'arrêter. Il garde sa lame en main pendant tous ses sorts.

## Les sorts

| Touche | Sort | Ce qu'il fait | Recharge |
|---|---|---|---|
| 1 | Cri | Anneau de 14,5 m. Chaque monstre atteint devient rouge pendant 7 s, accourt, et lâche le sort qu'il préparait. Jusqu'à six attaquent en même temps, au lieu de deux. | 8 s |
| 2 | Armure de feu | 5,5 s. Un coup de griffes ne fait plus reculer l'orc, et brûle celui qui l'a donné. | 14 s |
| 3 | Bande rouge | Coupe le sort du monstre sous la souris et le bâillonne 5 s. Portée 16 m. | 6 s |
| 4 | Tornade | 7 s, dirigeable. Un tourbillon de lame tout simple, puis l'épée en feu : le feu court de la garde à la pointe (1,1 s) et laisse une couronne de flammes. Un petit tourbillon se lève (2,6 s), puis une tornade de 15 m éclate autour de lui (4,2 s) et arrache des dalles au sol. Elle aspire les monstres jusqu'à 13 m ; la lame les coupe, les morceaux tournent en brûlant. À la fin il lâche tout : ce qui reste à moins de 6 m est soufflé. Aucune griffe ne le touche pendant ce temps. Une seconde pression lâche plus tôt. | 18 s |
| 5 | Salve | 2,3 s. Trois coupes à plat en marchant sur la horde : droite à gauche, retour, puis un long armé et une grande fente. Chaque coupe envoie une lame en croissant : 6 m de large, 11 m, puis 19 m. C'est une lame de feu fine, presque à plat, à hauteur de taille, faite de coups de pinceau qui repassent sans arrêt d'une pointe à l'autre, avec des brins et des étoiles qui courent sur le tranchant. Elle traîne derrière elle un sillage de feu, tranche ce qu'elle traverse, pointes comprises, et laisse le sol brûlé et craquelé de braise. Au bout de sa course, elle s'effiloche en braises et en éclats. Portée : 13, 16 et 29 m ; la dernière doit trouver encore du monde à faucher. Aucune griffe ne touche l'orc pendant ce temps. Le retour en garde se coupe par un clic ou un pas. | 14 s |
| 7 | Lien | Il décroche son collier et le fait claquer comme un fouet, de la main gauche, sur le monstre sous la souris (16 m). Un fil d'or saute de là au voisin le plus proche, huit monstres au plus, de plus en plus vite. Il tire : tous sont traînés devant lui, sonnés 1,7 s. Ils restent liés 4 s. N'importe quelle attaque enchaîne, même pendant la traction : ce qui en tue un court le long du fil et tue les autres de la même façon, l'un après l'autre. Les perles rentrent à son cou. | 12 s |
| Espace | Surf | 0,5 s, environ 8 m, dirigeable. Fauche ce qui se trouve devant. Un clic l'interrompt et part directement dans le premier coup. | 2,6 s |

Pas fait, à la demande de l'utilisateur : ultime.

## Le monstre lanceur

Un Écorcé sur quatre environ, deux au plus pour dix monstres. Il reste à 8,6 m, lève les griffes, et charge une boule de lumière froide pendant 2,6 s. Elle suit un peu l'orc et le fait reculer. Des flammes froides dans ses bois le signalent de loin.

## Comment c'est fait

- `Sorts.cs` : touches, temps de recharge, gestes, armure, surf. Ajouté par `Orc.Awake`, sans toucher à la scène.
- Gestes du haut du corps par le code, posés sur n'importe quelle animation : il crie en courant. Le surf est un vrai clip (`surf.py`), sur une sixième entrée du mélangeur.
- `Tornade.cs` : tornade. Le tour est posé par le code sur la pose du deuxième coup (septième entrée du mélangeur), à la bonne vitesse et sans nouveau clip. `Tornade.shader` : le corps, un volume parcouru rayon par rayon, ouvert entre la caméra et l'orc. `_M_FAUX` dans `Sort.shader` : la traînée, qui part de la lame réelle. `Ecorce.Aspirer`, `Prendre` : monstres tirés, puis emportés. `_Tornade` dans `Brume.shader` : la brume s'enroule autour de lui. Le volume ne porte que la fumée : il est dessiné à demi-taille par `BrumeVolume.cs`, juste après la brume, puis agrandi. `TornadeCoque.shader` : le feu net, à pleine définition, sur trois coques (filaments en spirale) et trois couronnes (flammes laissées par la lame). `Tornade.hlsl` : la forme de la colonne, son ouverture devant l'orc et sa lumière, partagées avec le sol, les flaques, le ciel et la brume. `_Coupe` dans `Solide.shader` : jusqu'où le feu a couru sur la lame. `Tornade.Poser` lève le bras pour tenir la lame à plat, à 1,25 m du sol ; `Traine.Relever` la laisse faire.
- `Salve.cs` : salve. Le geste est un vrai clip (`salve.py`, puis `salve_fbx.py`), dans `Modele/Salve.fbx`, sur une huitième entrée du mélangeur : `Orc.fbx` n'est pas touché. Chaque croissant est fait de huit nappes (`SalveLame.shader`), de trois sortes : quatre coups de pinceau, qui traversent l'arc en 0,44 s et recommencent avec un autre rayon, une autre largeur et une autre pente ; des rubans tournés vers la caméra (le halo, dessiné en premier, puis les brins et deux étoiles qui courent sur le fil) ; deux nappes de sillage dont le bruit est fixé au sol et étiré dans le sens du vol, or puis rouge puis lambeaux noirs. Elle s'ouvre dans le sens du coup. Sa forme (`Salve.hlsl`) est partagée avec le sol et les flaques : elle éclaire le sol, les roches et les corps, se reflète dans les flaques et laisse derrière lui des joints rouges, de la pierre noircie et des braises (`SillageSalve`). Traînée de lame, étincelles, pierres, éclats de la fin et poussière : `Editor/Salves.cs`, menu Orc > « 8 Salve », sur la même loi de vol que `Salve.Vol`.
- `Lien.cs` : lien. Les perles sont les siennes : `Editor/Liens.cs` (menu Orc > « 10 Lien ») en extrait une du modèle, et note où le collier se trouve sur l'atlas pour le cacher à son cou tant que le fouet est sorti (`_Collier`, `_SansCollier`). Un seul maillage, un os par perle, posé sur des courbes calculées. Le fouet est une vraie boucle qui court de la main à la pointe et accélère. Le fil est un seul ruban (`Lien.shader`). Places d'arrivée fixes, en éventail, jamais derrière son dos ; ceux qui sont derrière lui le contournent. `Ecorce.Retenue` : un monstre lié qui meurt passe sa mort aux autres.
- `Decoupe.cs` : une coupe prend environ 10 ms, huit d'un coup figeraient l'image. Celles du lien sont donc calculées sur un autre fil pendant les 0,09 s qui précèdent, pose tenue ; il reste 1,5 ms sur le fil principal. Les listes sont réutilisées et remplies au chargement.
- `Rideau.cs` : rideau de feu, en anneau (cri, allumage de l'armure) ou en traînée (surf). Dessiné par `Sort.shader`.
- Sol : les joints des dalles rougissent sous le cri et sous l'orc en feu (`_OrcOnde`, `_OrcFoyer` dans `Sol.shader`).
- `Bande.cs` : tissu calculé, rien de simulé. Un nouveau monstre doit seulement donner `Source`, `SourceSens` et `SourceRayon`, l'endroit d'où vient sa magie.
- `Orbe.cs` : boule du lanceur. `Ecorce.cs` : colère, bâillon, incantation.
- `Editor/Sortileges.cs`, menu Orc > « 7 Sorts » : fabrique les effets et les matières.

## Approches écartées

1. Un clip Blender par sort. Plus riche, mais il aurait fallu l'arrêter pour crier.
2. Un tissu simulé pour la bande. Plus cher, et différent à chaque essai.
3. Pour la salve : reprendre la pose du premier coup du combo trois fois, sans nouveau clip. Plus court, mais pas de revers, pas d'armé ni de fente : le troisième croissant sortait du même petit geste que le premier. Écarté aussi : un croissant à plat, comme celui du coup de base. Vu de derrière l'orc, ce n'est qu'une ligne : la lame est large, un peu relevée vers l'avant, et la caméra monte pendant le sort. Essayés et écartés : un mur de feu de 4,7 m (il se lisait comme un dôme), puis une vague de 3 m couverte de flammes (l'utilisateur a demandé « moins de hauteur, plus tranchant »), puis trois fils parallèles (trop pauvre), puis une bande de feu dégradée à fil blanc (« beaucoup trop basique »). Puis une lame noire dentée comme son sabre (« un peu trop basique, elle manque de peps »). Trois lames ont alors été montrées en jeu, un faisceau de brins, le même avec des épines de verre noir, et le brasier de coups de pinceau : l'utilisateur a choisi le brasier. Autres essais écartés : franges régulières (on aurait dit des plumes), fumées sombres (des cailloux), étincelles lancées vers l'avant (une pluie d'aiguilles).
5. Pour le collier : des perles géantes, ou un collier géant (premières maquettes, « pas totalement convaincu »). Un fouet de feu : trop proche de l'épée. L'utilisateur a choisi le fouet de la main gauche, puis l'or et le lien, le 2026-12-24. La résonance (les perles vibrent puis éclatent) n'est pas faite.
