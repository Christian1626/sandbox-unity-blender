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
| Les éléments de décor restent dans la même direction artistique que le jeu. | décor | idées de décor, 2026-12-22 |

## Pièges constatés

- **Image plate** : 90 % des pixels tenaient entre 44 et 71 sur 255. Mesurer la répartition avant de toucher aux lumières.
- **Reflets au sol** : les lampes qui éclairent l'orc de près font une tache beige sur la pierre mouillée. Les exclure du reflet.
- **Hachures dans la brume** : visibles en zoomant dans les ombres. Lisser le tirage des échantillons.
- **Sol répété tous les 64 m** : un grand repère unique réapparaîtrait. Décaler et varier.
- **Texture du sol** : elle noircissait à partir de 12 m de son centre. Vérifier loin du point de départ.
- **Coût** : la brume est l'élément le plus cher. Plafonnée à 540 lignes, l'image passe de 31,9 à 20,2 ms sans différence visible.
- **Horde** : la brume ne lit que les monstres voisins, par une grille. Trop réduire le détail des modèles casse crânes et bois.
- **Concepts de décor par GPT Sol** : il prend les tailles au mot, un petit élément devient invisible. Donner l'échelle et dire ce qu'on doit voir en premier.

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
- **Proposé, pas encore demandé** : arbres morts en silhouette (le plus gros gain visuel restant), poussières plus floues, panneau de touches qui se replie seul.

### Idées de décor (2026-12-22, aucun choix fait)
- **Références** : dix images dessinées par GPT Sol via Copilot, à partir d'une capture du jeu. `../blender/decor_concept/index.html`, prompts dans `idees.json`.
- **À faire avant de modéliser** : attendre le choix de l'utilisateur.
