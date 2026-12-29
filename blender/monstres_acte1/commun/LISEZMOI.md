# Outils communs des monstres de l'acte 1

Un monstre = un dossier `<nom>/` à côté de `commun/`, avec `scripts/`, `ref/` (et `SOURCES.md`), `travail/`, `rendus/`. Partir de `rodeur/scripts/` (quatre pattes, matières sèches) ou de `noye/scripts/` (debout, bras et mains, matières mouillées, rideaux, sortie du sol) ou de `vaincu/scripts/` (debout, armure, tissus, arme et bouclier tenus) : le copier et changer ce qu'il contient.

| Fichier | Rôle |
|---|---|
| `formes.py` | volumes : `lame` (éclat de bois ou d'os), `plaque` (os taillé), `tube`, `coque`, `os_long`, `faisceau` (membre en écorce : longs brins serrés, `eclats` courts posés dessus), `racine` (mousse, radicelles), `ronce`, `coulure` (vase ou algue qui pend, en perles, avec une goutte au bout). `elaguer(seuil)`, juste avant `maillage`, enlève les pièces que personne ne peut voir : près de 9 000 triangles sur le Noyé (`ecart=.006` pour de grosses racines bosselées). Armure et tissu : `tole` (plaque de tôle battue, bords déchirés ; rend la surface où poser le reste), `rivet`, `fente` (fissure), `etoile` (trou percé), `nappe` (feuille fermée posée sur une grille de points : tissu, empennage), `motte` (touffe). `PLI` : angle d'arête douce par matière. Chaque pièce est fermée et porte ses poids d'os. |
| `matieres.py` | sèches : bois, charbon, os, griffe, mousse, œil, cœur. Mouillées : `TREMPE` (bois clair mouillé), `POURRI` (bois brun-noir détrempé), `VERDI` (bois pourri sous une peau d'algues, vert olive), `OSM` (os mouillé), `OSC` (os le plus pâle, pour des côtes ou un bassin qui doivent se lire), `VASE`, `ALGUE`, `EAU` (gouttes), `TROU` (fond noir d'une orbite, d'une narine). Champ de bataille : `ACIER` (gris froid, usure claire aux arêtes, rouille brune), `RACINE` (racine sèche), `PLANCHE` et `POUTRE` (bois d'un bouclier), `TISSU` (gris, taché, troué), `PLUME`. `trempe` pose un film d'eau par plaques sur n'importe quelle matière. `bois(seuil=)` règle la part de mousse. `materiaux(noms, yeux=, coeur=, mousse=)` reçoit la place des pupilles, du centre du cœur et des points (place, rayon) où la mousse et la croûte noire prennent sur l'os ; `oeil='fente'`, `'rond'` ou `'amande'` (braise derrière la fente d'un heaume), `foyer_` et `large` règlent la taille et la forme du blanc du cœur ; `cuire` écrit Couleur, Normale, Masque |
| `squelette.py` | `membre` (bras ou jambe de deux os, plié vers un pôle), `Pistes` (clés), `foulee` (un pied sur un cycle, sans glissement), `Chaines` (queue, touffes, lambeaux sur ressorts), `clip` (écrit une action, ferme la boucle ; `part=False, sol=-9.` pour un clip d'apparition qui ne part pas de `Repos` et traverse le sol ; `heurte=` : capsules `[(a, b, rayon)]` que les lambeaux ne traversent pas, cuisses et tibias) |
| `apercu.py` | fond, lumières, caméra, rendu rapide (EEVEE) ou soigné (Cycles) |
| `planche.py` | maquette contre rendu au même cadrage ; planche d'images d'un clip |
| `jeu.py` | maille à 4 os par sommet, atlas, clips, cuisson, puis `<Nom>.blend` final ; essai d'export FBX sans chemin local |
| `mesures.py` | os qui se retournent, glissement des pieds, sol, boucle, faces retournées, membres qui se croisent |
| `scene.py` | le `.blend` final à côté de l'orc, lune et brume du jeu (`decor.py` de l'Écorcé), caméra du joueur ou caméra qui suit |

## Ce que donne un monstre

- `scripts/modele.py` : `NOM`, `DETAIL` (place dans l'atlas par début de nom d'os), `construire()`.
- `scripts/rig.py` : `OS` {os: (parent, tête, queue)}, `squelette()`, `chaines()`, `GROUPES` et `VOISINS` pour les mesures (les pieds s'appellent `patte...`). Il faut les os `coeur`, `oeil_L` et `oeil_R` : la lumière et les yeux du jeu s'y accrochent, les os des yeux pointent vers l'extérieur. L'échelle de `coeur` est animée : le cœur brille quand il gonfle.
- `scripts/clips.py` : `CLIPS` {nom: (pose, durée, boucle, vitesse, cœur, queue)}, `ecrire_clips(armature)`. Durées en nombre entier d'images à 60 par seconde. `PLACE` {nom: (x, y, angle)} dit où le poser devant l'orc pour `scene.py`. `LUEUR` dans `modele.py` (1 par défaut) baisse la lumière et les reflets du cœur dans `scene.py` : une peau mouillée en renvoie trop.

Repère : la créature regarde vers -Y, Z en haut, en mètres.

## Enchaînement

```
B="/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P"
$B rodeur/scripts/voir.py -- profil,trois,tete /chemin/essai 32 .7      # poses de la maquette
python3 commun/planche.py cote maquette.png x0,y0,x1,y1 essai_profil.png planche.png
$B rodeur/scripts/film.py -- Course cote /chemin/co 0 24 2 520           # images d'un clip
python3 commun/planche.py clip planche.png 4 /chemin/co_*.png
$B commun/jeu.py -- rodeur maille,clips                                  # quelques secondes
$B commun/mesures.py -- rodeur
$B commun/jeu.py -- rodeur cuire,final 4096                              # rodeur/Rodeur.blend, textures dedans
$B commun/scene.py -- rodeur jeu Attaque /chemin/at 0 130 2 1280         # caméra du joueur, à côté de l'orc
$B commun/scene.py -- rodeur suivi Course /chemin/co 0 78 2 1280         # caméra qui suit
ffmpeg -framerate 30 -pattern_type glob -i '/chemin/co_*.png' -crf 18 -pix_fmt yuv420p course.mp4
```

## Pièges

- Jamais `read_factory_settings` : il désinstalle les bibliothèques des extensions de Blender. `apercu.neuf()` vide la scène.
- Changer le modèle change la suite du hasard : `alea.seed` est posé dans `construire()`, et `jeu.py clips` reconstruit le modèle pour retrouver les articulations. Lancer `maille` et `clips` ensemble après tout changement du modèle, puis `cuire` et `final`.
- Un os dont le tube finit loin de sa cible (`patte trop courte` à l'écriture des clips) : rapprocher le corps ou raccourcir la foulée.
- Les matières sont rangées dans `travail/maille.blend` : après un changement de `matieres.py`, relancer aussi `maille`, sinon `cuire` reprend les anciennes.
- `Solide.shader` multiplie la couleur par 1,35 : régler les couleurs avec `voir.py`, `cuire` retire ce facteur. Contrôler la cuisson avec `voir.py -- profil,trois,tete /chemin/f 64 1 final`.
- La lumière du cœur dans `scene.py` n'a pas d'ombre : elle est à l'intérieur d'un volume fermé, qui l'avalerait. C'est elle qui annonce l'attaque vue de la caméra du joueur.
- Blender 5.2 plante parfois au premier rendu Cycles (`MetalKernelPipeline::compile`) : `apercu.py` coupe le cache en cause. Vérifier quand même que l'image existe avant de continuer.
- Les clips se jouent sur place : `V_MARCHE`, `V_COURSE` et `avance(t)` de `clips.py` disent de combien le jeu déplace la créature. `mesures.py` et `scene.py` en tiennent compte.
- Un clip joué une seule fois (`Attaque`) part de la première image de `Repos` et y revient (`repos=` de `clip`) : sans cela la queue s'arrête en plein balancement, 40 cm à côté. `scene.py` enchaîne sur `Repos`, jamais sur une image tenue.
- Une pièce cache ce qu'elle ne devrait pas : lancer des rayons depuis la caméra et compter les pièces touchées, au lieu de deviner.
- Attendre la fin des autres Blender : comparer le programme lui-même (`ps axo args`, premier mot), pas toute la ligne, sinon la commande qui attend se trouve elle-même.
- `unity_plus_tard/` garde ce qui a été écrit pour l'import dans Unity (jamais lancé) : table des monstres, composant, banc de capture, modification de `Construire.cs`.
- Une grande lame fine fait « papier » : garder de l'épaisseur (`e` de 0,30 à 0,45 fois la largeur), `plis=2` et `n=3` pour les grandes, le bout effiloché que `lame` fait toute seule, et mettre la fibre dans la matière plutôt que dans les triangles.
- `faisceau` : des brins qui commencent tous au même endroit font un membre en bambou. Garder `longs` au-dessus de 0,5 et mettre les morceaux courts dans `eclats`, qui les répartit.
- La lueur des yeux sur l'os et le blanc du cœur se calculent à la place de la pose de repos : ils ne sont justes qu'après la cuisson. Les juger avec `voir.py ... final` ; une cuisson d'essai en 2048 prend moins de 20 s.
- `dessous` (faces d'une lame tournées vers le corps) reçoit moins de place dans l'atlas ; `jeu.py final` retire cet attribut.
- Les lambeaux sont des os et leur balancement est chaotique : arrondir leurs points à 0,01 mm suffit à en faire partir quatre autrement. Pour changer un modèle sans toucher à ses clips, écrire leurs points en entier (`PENTE` du Rôdeur).
- Un membre se plie avec `membre`, jamais avec `ik` et un pôle vu de chaque os : l'os se retournerait de 180° en une image dès qu'il croise la direction du pôle. `membre` fait rouler les deux os avec la charnière du membre entier, qui ne dépend que de la pose. Les articulations et les pieds ne bougent pas pendant un retournement : seule la mesure de rotation le voit.
- Un lambeau (raideur 0 dans `chaines`) part dans toutes les directions : aucune orientation continue ne se calcule à partir de sa seule pose. `Chaines` le tourne depuis l'image d'avant et le ramène peu à peu vers son parent ; le fondu de `clip` ferme la boucle. `FOUET` borne sa vitesse : sans cela, 7 cm d'écorce claquent de 140° en une image.
- Après chaque changement de clip, lancer `mesures.py` : il finit par `ROTATIONS bonnes`, ou par `ROTATIONS ECHEC` et un code d'erreur, avec les os et les images en cause, si un os tourne de plus de 60° entre deux images ou si une boucle ne se ferme pas. Les vrais gestes les plus rapides du Rôdeur font 38° (avant-bras pendant la frappe) et 45° (lambeau).
- Mouillé, ce n'est pas « rugosité basse partout » : tout devient plastique ou blanc sous la lune. Garder le bois à 0,55-0,75 et poser l'eau par plaques et par gouttes (`trempe`), avec un creux plus noir que le reste. Une grande pièce lisse (boule d'épaule, disque de vase) fait une tache blanche : la casser ou changer sa matière.
- Un éclat planté sur le dos se fait en `tube` à arêtes (`cretes=.16, bosses=.22`) avec une ou deux fibres qui se décollent, pas en `lame` : de profil une lame reste un triangle plat.
- `film.py` calcule 8 échantillons par image : les matières mouillées s'y couvrent de points blancs. C'est le rendu rapide, pas la matière. Juger avec `voir.py ... final` à 48 échantillons ou plus.
- Bras : `main_` porté par la poitrine (`suit_=1`) pour marcher et respirer, fixe dans l'espace de la créature (`suit_=0`) pour frapper ou s'appuyer au sol ; `plat_` pose la main à plat quoi que fasse l'avant-bras. La main a besoin de 4 à 6 cm de plus que ce qu'on croit pour ne pas entrer dans le sol au coup.
- Un coup avec les deux mains : décaler l'une de 1/80 s et la garder plus près. Au-delà, elle est encore à un mètre du sol quand l'autre touche.
- Bras levés au-dessus de la tête : c'est l'annonce la plus lisible de la caméra du joueur, l'orc cache tout ce qui est sous son épaule.
- Une base qui se penche s'enfonce par son bord : `bord()` dans `noye/scripts/clips.py` la relève d'autant. `noye/scripts/appui.py` sépare, pour un pied traîné exprès, ce qui glisse en portant (0) de ce qui traîne (voulu) ; `mesures.py` mélange les deux.
- Des racines qui suivent le sol se calculent, sans ressort : `couche()` dans `noye/scripts/rig.py` tourne chaque segment pour que son bout reste à sa hauteur, en tenant compte de l'inclinaison de la base.
- `fondre` dans `clip` garde le sens de rotation d'un lambeau pendant le retour à `Repos` ; le plus court chemin change de côté quand il passe le demi-tour (84° en une image sur le Noyé).
- Un changement dans `commun/` : reconstruire le Rôdeur dans une copie (`commun/` et `rodeur/scripts/` dans un dossier neuf, `maille,clips` puis `mesures.py`) avec l'ancien et le nouveau `commun/`, et comparer les deux textes. Ne pas le relancer sur place : ses points de lambeaux et son `.blend` sont livrés.
- Un membre qui « fait caisson » : le tube du genou au sol commençait par un bout plat. Tracer une seule ligne de la hanche au sol (`ligne`, `RAYONS`, `rayon(u, angle)` dans `noye/scripts/modele.py`) et tout poser dessus (tronc, lanières, racines) avec des départs à des hauteurs différentes : aucune pièce ne commence ni ne finit au genou.
- Une racine s'étale en courbe creuse : sa hauteur suit `(1 - f) ** 2` quand elle s'éloigne. Si la ligne du membre fait un angle à la cheville, toutes les racines font le même zigzag : adoucir la ligne, pas les racines.
- Le tronc au ras du sol est rigide avec l'os du pied : trop large, son bord entre dans le sol quand la base bascule. Le resserrer en bas (`{9.: .76, 10.: .64}`) ; les racines, qui ont leurs os, donnent la largeur.
- Hachures sur une grande pièce : la fibre du relief tombe à environ 3 points de l'atlas. L'élargir pour les matières mouillées (`strie=.5`), pas agrandir la texture.
- Arêtes vives sur un tube à 6 pans : l'angle entre deux pans est de 60°, `PLI` doit être au-dessus (62 pour les bois mouillés).
- « Trop noir » se mesure : même cadrage que la maquette, puis médiane, 80e centile et part de vert olive par zone. Régler d'abord le choix des matières par zone (`teinte`), puis leur couleur.
- Des plaques de mousse en triangles font des feuilles plates. La mousse se peint dans la matière de l'os (`mousse=`), avec quelques brins posés dessus.
- Un œil rond : fond `TROU`, anneau sombre, anneau d'os épais, et aucune plaque de joue qui passe entre l'œil et la caméra. Une lueur trop forte sur l'os fait un aplat turquoise : `sources=[(p, .013, 2.)]`.
- Une graine de hasard par partie (`construire()`) : retoucher la jambe ne change plus le dos.
- `elaguer` jette de grosses racines entières : les quatre coins d'une face bosselée ne sont pas dans un même plan, et les rayons partaient sous la peau. `ecart=.006` les fait partir au-dessus (Vaincu : 281 pièces enlevées avant, 156 après). La valeur par défaut n'a pas changé.
- Acier : `Solide.shader` n'a pas de métal. Il se fait avec la couleur, l'usure claire des arêtes et la rugosité par plaques. Un réseau serré de fissures fines dans la matière fait du marbre : peu de fissures, larges, posées avec `fente` et `etoile` sur la surface que rend `tole`.
- Tissu : des anneaux lisses autour du cou ou d'une hampe font des tuyaux. Utiliser une bande froissée (`nappe` au cou, `coque` à rayons alternés sur la hampe). Des fils (`racine` en `TISSU`) au bas des lambeaux cassent les dents triangulaires.
- Arme tenue : `poing` et `poignee` dans `vaincu/scripts/modele.py` ferment la main autour d'une barre, prise en biais de 25°. L'os de l'arme est enfant de la main ; `poser` dans `rig.py` part de la place de l'arme et en déduit poignet, coude et épaule. La main ne quitte jamais la barre, et `poser.poignet` et `poser.coude` donnent les angles à surveiller.
- Un grand bouclier traverse le casque et la cuisse avant dès que le corps s'affaisse ou se fend : regarder ces deux paires dans les croisements de `mesures.py`. Il cache aussi tout le geste vu de la gauche : filmer l'attaque de la droite (`droite` dans `vaincu/scripts/film.py`).
- La caméra et les lumières de `noye/scripts/voir.py` ont changé à la passe 2 (second contre-jour bleu) : pour un avant/après, refaire l'avant avec ce fichier et l'ancien `.blend`.
- Arme et bouclier : ce sont eux qu'on anime, dans l'espace de la créature (`lance`, `lanceR`, `bouclier`, `bouclierR` dans `vaincu/scripts/clips.py`) ; le poing, le poignet, le coude et l'épaule suivent (`poser` de `rig.py`). La pointe se contrôle ainsi directement à l'impact.
- `TROU` ne reçoit qu'un dixième de la place dans l'atlas (`jeu.py`). C'est bien pour un fond d'orbite, pas pour une fissure de 4 mm : elle tombe sous un pixel et prend la couleur de l'acier voisin. Renommer la matière après `maillage` (`FISSURE` dans `vaincu/scripts/modele.py`).
- `tube` avec deux points et `sub=1` ferme un de ses bouts à l'envers : `mesures.py` le compte dans `retournees`. Mettre `sub=2`.
- `elaguer` jette aussi un fond sombre ou une côte qu'on voit entre deux pièces : protéger leur matière (deuxième argument) quand la poitrine est ouverte.
- Cœur visible entre des côtes : des lambeaux en `lame` font des triangles plats turquoise. Une masse, des veines en `tube` qui vont aux côtes, des racines sombres devant, et `coeur=` avancé vers la caméra pour que le blanc tombe sur la face qu'on voit.
- Poitrine ouverte : la lumière du cœur peint tout le corps en cyan pendant l'annonce. Baisser `LUEUR` (0,16 pour le Vaincu).
- Tissu : `toile` dans `vaincu/scripts/modele.py`. Deux ondes de plis qui dérivent en descendant, une rangée du bas où un brin sur deux est long (vraies pointes), des accrocs à trois coins (`percer`), une forme libre (`chute`). Une nappe à plis réguliers et de couleur unie fait une planche ; un trou d'une case entière se lit comme un carré.
- Pagne en marche : une seule chaîne au milieu, et il se met en paquet entre les jambes. Trois chaînes (une par cuisse, une au milieu), toutes les épaisseurs pondérées par leur place en largeur, et dans `durs()` deux rails par cuisse, sinon le tissu glisse d'une cuisse ronde. Le bouclier cachait ce défaut : regarder le bas du corps sans l'arme. `vaincu/scripts/pagne.py` mesure ce que `mesures.py` ne regarde pas (tissu dans les jambes, tissu contre bouclier et lance).
- Un vide noir au milieu du corps venait d'`elaguer`, pas du modèle : à .09, il jetait les racines du ventre, vues seulement entre deux pièces. Baisser le seuil (.03) et ôter plutôt les faces enterrées une à une : `enterrees` dans `vaincu/scripts/modele.py` rend 8 000 triangles sur 48 000 (dessous de racines, dos de plaques). Ni le tissu ni une arme ne comptent comme cache : ils bougent. Ensuite `mesures.py` annonce des arêtes ouvertes et des pièces retournées, c'est normal : `fermees` fait ce contrôle juste avant.
- Membre qui ressemble à un pantalon : `Membre.herisse` (moignons, échardes, radicelles) et `noeud=` dans `tresse` cassent le contour. 32 pièces par jambe suffisent.
- Fer de lance vu par la tranche : tourner le plat de 40° autour de la hampe, du côté de la caméra du jeu pendant l'annonce, et vérifier sur les images de l'annonce, pas sur la vue de la maquette. L'arête n'est vive que si l'angle entre les deux pans dépasse `PLI` (40° pour `ACIER`).
- Clair dans l'aperçu ne veut pas dire clair dans le jeu : la lune de `scene.py` blanchit un bois que `voir.py` montre brun. Régler les couleurs sur les deux.
- La mousse, comme la lueur, se juge après la cuisson : l'aperçu la calcule à la place de la pose, il en montre beaucoup moins.
- Un grand bouclier cache tout du côté gauche, où se tiennent `suivi` et `profil` : `vaincu/scripts/scene.py` filme de l'autre côté. Dans `PLACE`, mettre le monstre à 2 m ou plus sur le côté, sinon l'orc le cache.
- Comparer deux versions de `commun/` : au-delà des mesures, comparer sommets, faces, uv et clés des clips, puis un rendu de chaque monstre pixel par pixel.

## Géants et chaînes (leçons du Gardien enchaîné)

`gardien/scripts/` est la base pour une créature de plus de 5 m. Il n'utilise de `commun/` que le squelette, les pistes, l'écriture des clips, `mesures.py` et le décor ; ses formes, ses matières et ses deux atlas sont à lui.

- Corps taillé dans un champ de distances (`corps.py`, `bloc.py`), puis réduit et cuit sur le maillage léger. Bien plus proche d'une peau momifiée que des tubes posés côte à côte, et 1 minute de calcul au pas de 12 mm.
- Coordonnées de fibre le long d'un membre : moyenne douce des points proches de la ligne (sigma² 0,09), jamais l'indice du plus proche. Sinon la peau fait des marches d'escalier aux articulations.
- Pierre : les joints cachés entre les blocs coûtaient la moitié de l'atlas (174 m² contre 85). `boucher` de `bloc.py` remplit ce qu'une boule de 4,5 cm ne peut pas atteindre depuis l'extérieur.
- Des dalles longues et parallèles font un rideau. Un morceau de mur se lit quand chaque pierre est tournée à sa façon (13°), coupée par deux plans de cassure, et que l'ensemble se resserre par paliers vers le bas.
- Deux atlas : une cuisson par atlas, les pièces cachées ou montrées selon la passe. Avec `use_clear=False`, Blender marque toute l'image comme remplie : calculer soi-même ce qui est couvert (une passe d'émission blanche), puis étaler la couleur sur 10 points. Autrement les coutures sont noires.
- Maillons de réserve, tous au même endroit au repos : les écarter pour la cuisson, sinon ils s'assombrissent entre eux.
- Maillon à section ronde : angle de lissage `PLI` à 62.
- Chaîne tendue entre deux points (`Lien`), pendue à ses deux bouts (`Flanc`) ou par un seul (`Libre`), dans `rig.py`. Corriger les longueurs depuis les deux bouts, puis donner le dernier mot à la longueur. Après un mélange de deux formes (fin de boucle, retour à `Repos`), refaire les longueurs : sinon un maillon s'écarte de 30 cm.
- La rotation d'un maillon se porte d'une image à l'autre (`Tourne`) ; la torsion qui reste à la fin s'étale sur tout le clip. Calculée depuis la pose seule, elle saute de 100 à 150°.
- Un clip en boucle ne part pas de la première image de `Repos` : le remettre dans cet état à l'image 0 faisait sauter toutes les chaînes.
- Un bloc qui passe au-dessus de la tête se décrit par un angle autour du poignet (`ang_`, de 0 à 360), pas par des points de passage : il fait un vrai tour sur sa chaîne et retombe debout.
- Point le plus bas d'un bloc pour n'importe quelle inclinaison : garder 700 points de sa coque (`coque_bloc`). Il se pose alors juste au sol et ne s'enfonce qu'à l'impact.
- Un pied qui arrive sur le talon : `relev` de `clips.py` calcule sur les vrais points du pied de combien le relever.
- Caméra avec un boss de 10 m : celle du joueur perd tout ce qui est au-dessus d'environ 6 m. `BOSS` de `gardien/scripts/scene.py` (plans `boss6`, `boss16`) garde ensemble l'orc, la tête et le bloc levé. Mesurer d'abord l'angle le plus haut sur tout le clip : le bloc monte à 18,2 m, pas à 16 comme estimé.
- Mélanger deux formes d'une chaîne en ligne droite traverse ce qui est entre elles. Faire en sorte que les deux soient du même côté de l'obstacle : ici, la chaîne de cheville au repos est couchée à l'extérieur du pied.
- Peau de momie : creux peu profonds (le cœur du membre rempli à 0,92 de son rayon) et creux plus sombres mais jamais noirs. Des fentes noires sur une peau claire font une écorce de bouleau, surtout sous la lune : la juger dans `scene.py`, pas seulement dans `voir.py`.
- Pagne : des bandes qui finissent chacune en une seule pointe large. Sur la cuisse elles suivent l'os de la cuisse, entre les jambes et derrière elles pendent.
- Regarder sous la gorge quand la tête est baissée : le moignon du crâne doit viser le cou, sinon il ressort en boule.
- Décor de nuit pour un géant : `gardien/scripts/scene.py` agrandit le sol et la brume, recule les caméras et garde l'orc dans tous les plans. La brume du décor commun couvre tout au-delà de 11 m.
- Échelle de `gardien/scripts/voir.py` : un facteur (.7). Avec 70, Blender calcule une image de 93 000 points de large et semble bloqué.
- Un Blender qui semble bloqué pendant des heures : le Mac dormait. `pmset -g log` le dit.
- Effets au sol d'un géant (`gardien/scripts/effets.py`) : les dalles cassées sont les cellules du sol du décor, relues puis coupées le long de leurs propres joints. Chaque morceau garde comme coordonnée de texture la place qu'il avait avant (`repos`), donc rien ne saute à l'image du choc.
- Poussière : au premier essai elle était blanche comme de la mousse, puis lisse comme de la glaise. Couleur presque aussi sombre que le sol, relief faible, bord très doux, et peu de panaches au centre, sinon ils cachent le cratère. L'orc doit rester visible dedans : 1,9 m de large et 40 cm de haut au plus pour la nappe qui roule.
- Corps qui tourne : tout le geste s'écrit dans un espace qui tourne autour de la plante du pied d'appui (`P['tour']`, `AXE`), blocs et pied libre en azimut et distance. Le pied d'appui ne pivote que pendant que l'autre est en l'air, comme au lancer du marteau.
- Chaîne tendue à 40 m/s : la simulation reste en retard et fait une vague. `Lien.pas(droit=True)` la mélange à une ligne droite quand elle est tendue, puis refait les longueurs.
- Maillon qui sort du fer : il passe de l'axe du fer à la ligne de la chaîne peu à peu. D'un coup, il tournait de 100 à 170° en une image.
- Un clip qui place lui-même les mains doit partir des mains de la garde une fois tirées par les chaînes (`moulinet.garde`), sinon elles sautent de 35 à 58 cm à l'enchaînement.
- Caméra de boss : le réglage se choisit selon le sort (`CADRE` de `scene.py`). `Moulinet` ne monte pas au-dessus de la tête : objectif un mètre plus haut, champ 54°, sinon la moitié de l'image est du ciel.
- Un abri se mesure : pour chaque image, distance entre l'endroit et tout ce qui passe à moins de 2,3 m du sol, pieds compris. À l'œil, « collé à lui » semblait sûr, mais son pied passait sur l'orc à chaque tour. Montrer aussi comment on y entre, sinon l'abri a l'air de ne rien coûter.
- Dalles cassées qui font carton : il manquait trois choses. Le grain du sol sur le dessus (`dark_rock_02`, coordonnée `repos`), une cassure de pierre scannée plus claire que le dessus, et des tailles très inégales : quelques plaques de deux ou trois dalles qui basculent d'un bloc (`plaques`), puis beaucoup de petits morceaux, presque rien entre les deux.
- Une dalle entière garde des côtés sombres : la cassure claire dessinait tous les joints autour des dalles intactes.
- Ombre d'annonce : une ellipse floue se lit comme un trou. Prendre le contour de la coque de l'objet (`Signe`), multiplier la couleur du sol au lieu de la remplacer pour garder les joints, et resserrer le bord pendant la chute.
- Bout de chaîne libre dans un corps qui tourne : sans frein de l'air, la force centrifuge le tend comme un bâton. Traînée au carré de la vitesse, onde qui descend la chaîne, et le poignet ne l'entraîne qu'à moitié (`Libre`).
- Pagne : une bande suit le poids de son milieu, pas de ses bords, sinon les bandes voisines restent soudées et font un panneau.
- Étincelle : largeur nulle à la queue, pleine à la tête, retard propre à chacune (0,02 à 0,10 s), quelques très longues et beaucoup de courtes.
- Brume déchirée : le trou seul fait une tache noire, les lambeaux seuls font des coups de pinceau. Les deux ensemble, faibles, et les lambeaux aspirés derrière le bloc (`SILLAGE`). En ajouter diminue la place de la poussière : l'orc doit rester lisible.
- Lancer un bloc au bout de sa chaîne : le fer suit l'avant-bras, pas la main. Tant que le coude reste plié, chaque maillon qui sort tourne de 80 à 95° en une ou deux images. Le bras doit aller chercher le bloc (`fleau`, de 4,66 à 5,85 s) : c'est plus juste, et l'angle tombe à 42°. La main reste derrière le bloc, sinon elle le rattrape et la chaîne rentre pendant le vol.
- Une chaîne sort ou rentre à moins de 12 maillons par seconde quand elle part à plus de 100° du fer. Le maillon qui sort tourne à vitesse constante, sans adoucir le départ ni l'arrivée : l'adoucir ajoutait la moitié à la vitesse au milieu.
- Une main qui saisit une chaîne tendue : `paume` donne le milieu de ce que la main fermée tient ; sept corrections suffisent pour l'y amener. Ne partir qu'une fois le corps revenu en avant, sinon le bras est trop court de plus d'un mètre.
- Fente qui annonce un coup : à 30 m/s et 20 cm de large on ne la voit pas. À 14 m/s, 40 cm, bords relevés, avec trois branches, elle court vers le joueur et se lit aussi en caméra normale.
- Dalles touchées deux fois (la fente, puis le choc) : deux jeux de morceaux, le premier visible jusqu'au second coup (`FX_Levres`). Sinon la fente s'arrête au bord du futur cratère, juste là où est le joueur.
- Gravier d'annonce posé au sol dès la première image : il trahit l'endroit avant le geste. Le faire sortir de la fente (`NAIT`).
- Dans la caméra de boss, le joueur attend à la distance où le coup arrive. Placé plus près, il a l'impact dans le dos, au bord de l'image.
- Anneau de barreaux et sortie à repérer : sur les côtés de l'écran les barreaux se masquent les uns les autres, un trou n'y paraît pas. Le mettre face à la caméra (`BRISE = 157`), 2,4 fois plus large que les autres places. Le sol nu, le moignon de 2,1 m et le morceau tombé à côté suffisent, sans couleur.
- Les traverses de la grille sont basses et hautes du côté de la caméra, à mi-hauteur au fond : le joueur reste visible entre elles.
- Traverses qui glissent quand l'anneau se resserre : devant pour un barreau, derrière pour le suivant.
- Objets animés par script (aucun os libre) : une seule fonction `barre(j, t)` donne la pose, et sert à l'image, à la mesure et plus tard au jeu.
- Mesurer un abri avec les objets d'effet compris : les barreaux frôlaient un bloc (3 cm) alors que l'image ne le montrait pas.
- Coudes et genoux : jamais sous 60°, mesurés sur tous les clips (`gardien/scripts/angles.py`). En dessous, l'avant-bras se couche sur le bras et la peau fait une poutre sciée. La limite est dans `rig.py` (`COUDE`) : la main s'écarte de l'épaule, en douceur sur les 30 derniers centimètres.
- Prendre des barreaux à deux mains (`prise` de `gardien/scripts/rig.py`) : les doigts se calculent dans la main une fois en place sur le barreau, puis la vraie main les emporte. La base du doigt doit suivre la vraie main : placée sur la main idéale, les doigts s'étiraient de deux mètres pendant l'approche. Aucune mesure ne le montrait, il a fallu regarder de près.
- Barreaux qui plient : pivots sous le cercle du haut et du bas, et chaque barreau se tasse vers le côté. Écartés seulement en leur milieu, ils laissaient 30 cm et cachaient encore les yeux.
- Lumière forte qui sort d'une tête : trois lampes. Le projecteur ignore le corps (liens de lumière) et une copie des barreaux et des mains l'arrête ; une seconde lampe, cent fois plus faible, éclaire le masque ; un point sans ombre montre le visage. Avec une seule, les barreaux à 50 cm brûlent en blanc et le visage disparaît.
- Montrer le visage : la lumière se retire une demi-seconde quand les barreaux sont ouverts, puis jaillit de côté. Tournée vers la caméra, elle le cache toujours.
- Brume éclairée : des fils qui suivent les rayons et des remous qui les croisent. La densité seule fait un cône lisse.
- Pierre qui blanchit : une image du sol donne la seconde où la lumière touche chaque point (`carte` de `phare.py`). Elle sert à la couleur, aux éclats et à la mesure de l'abri. Filtrer les points seuls (majorité sur 5 × 5), sinon la lumière rasante laisse des rayures.
- Tomber de tout son long : la vitesse est celle d'une barre de 11 m qui bascule (`tombe` de `clips.py`), rien n'est dessiné. Il touche dans l'ordre bassin, torse, avant-bras, blocs, tête, en 0,3 s.
- Bras d'un corps couché : les mains loin devant et les coudes tournés vers le dehors. Mains près des épaules, les coudes restaient dressés à 2,5 m du sol.
- Chaîne qui se retourne pendant qu'on la ramène : essayer des clés au hasard autour des bonnes et garder celles où aucun os ne tourne de plus de 54° par image. Cinq essais, une minute.
- Le joueur ne court pas plus vite que dans le jeu : 4,89 m/s (`vCourse` de `Orc.cs`). Les premiers chemins allaient jusqu'à 9,7 m/s et montraient des fuites impossibles.
- Pierre projetée : la coucher sur sa plus grande face (`pose_plat` de `effets.py`). Posée sur une pointe, elle a l'air de flotter.
- Faisceau qui passe face à la caméra : amincir la brume à ce moment-là seulement (`FACE` de `phare.py`), sinon l'image se noie. Une brume qui renvoie la lumière en arrière a été essayée : la lune la rend laiteuse, refusé.
- Corps couché : mesurer le point le plus bas de chaque partie, pas seulement du corps entier. Un genou à 50 cm sous terre et une tête en l'air donnent un « plus bas » qui a l'air juste.
- Tête d'un géant à plat ventre : la poser sur la joue, yeux du côté du joueur. Face contre terre, on ne lit plus rien.
- Un abri doit être vrai pour les effets aussi : l'onde s'arrête aux pieds du géant, sinon le joueur à l'abri voit le sol sauter sous lui.

## Gardien enchaîné : ce que Unity devra refaire

Mètres, secondes, repère de la créature : elle regarde vers -y, sa droite est du côté -x. Le FBX porte le corps, les fers, les chaînes et les blocs. Tout le reste est fait par script dans Blender et n'est pas dans le FBX. Les nombres sont en tête de `clips.py`, `effets.py`, `herse.py` et `phare.py`.

| Clip | Annonce | Zone de touche | Abri | Ouverture | Effets à refaire |
|---|---|---|---|---|---|
| `Attaque` 6,95 s | 0,55 à 1,86 ; ombre du bloc en (-1,1 ; -6,85), rayon 1,9 | 2,27 : rayon 2,75 | hors de l'ombre | 2,5 à 4,05 : il souffle sur son bloc coincé | ombre, cratère, dalles, poussière, étincelles, sillon du bloc de 4,05 à 5,50 |
| `Pietinement` 3,4 s | 0,30 à 1,36 ; ombre du pied en (1,48 ; -2,45), rayon 1,7 | 1,36 : rayon 2,45 | hors de l'ombre | aucune | ombre, cratère, dalles |
| `Moulinet` 16,7 s | 0,45 à 1,6 ; son pied fait sauter un anneau de dalles à 1,24 | les blocs, suivis par leurs os, de 1,6 à 9,9 : de 3,7 à 7,6 m de l'axe, puis jusqu'à 16,2 m. Chocs à 9,70 et 9,86 | 4,3 m devant l'axe, à partir de 5,5 | 9,9 à 12,5 | anneau de dalles, deux sillons, deux cratères, brume déchirée |
| `Fleau` 13,6 s | 3,02 : le pied ouvre une fente qui court vers le joueur à 14 m/s | bloc droit de 4,50 à 5,22, choc en (0 ; -16,8), rayon 3,1. Retour de la chaîne sur tout son côté droit, 9,0 à 11,7 | de côté au jet, puis de l'autre côté de la chaîne (x > 1,5) | 5,3 à 7,8 | fente, cratère, sillon du retour, gravier |
| `Herse` 13 s | 2,45 : les dalles gonflent en anneau, centre (0 ; -12,9), rayon 5,3 | 3,35 : les barreaux sortent. Tractions à 4,80, 6,25 et 7,70 : rayons 4,05, 2,90 et 1,80 | dehors, par la place du barreau brisé (`BRISE`) | tête basse de 3,35 à 9,3 ; environ 3 s pour qui sort à 6 | 19 barreaux, un objet chacun, placés par `barre(j, t)` ; fentes ; retombée à 9,05 |
| `Cage` 15,6 s | blocs jetés, avec leur ombre, au sol à 2,00 et 2,12 ; barreaux qui plient de 3,40 à 4,50, lumière qui suinte puis se retire | lumière de 5,32 à 9,10, de sa droite (-58°) à sa gauche (62°) | derrière son bloc gauche, (6,1 ; -10,6) | 9,1 à 12,4 | projecteur à ombres, brume éclairée, pierre blanchie et écaillée là où la lumière est passée, étincelles à 9,11 |
| `Chute` 19,7 s | 0,6 à 3,3 : il hisse ses blocs, part en arrière ; l'ombre du corps grandit de 3,55 à 6,12 | bassin 5,95, torse 6,04, avant-bras 6,12, blocs 6,19, tête 6,25. L'onde part du corps entier à 12 m/s, s'éteint à 12,5 m et s'arrête à ses pieds | entre ses jambes puis derrière ses pieds, (0 ; 2,6) | tête à hauteur d'orc de 6,3 à 13,3 ; il se relève de 12,25 à 15,25 | ombre du corps et des blocs, sept cratères, onde de dalles, fentes, sillons du retour de 14,35 à 17,25 |

- **Barreaux de `Herse`** : la même fonction `barre(j, t)` place l'objet et sa collision. Estomper ceux qui passent entre la caméra et le joueur.
- **Lumière de `Cage`** : un rayon par point du sol contre les deux blocs dit si la lumière touche. Le même calcul doit servir à l'image et aux dégâts, sinon l'abri ment. La direction vient de l'os `tete` (`lampe` de `phare.py`), la force de la table `FORCE`.
- **Caméra de boss** (`CADRE`, `SUIT`, `BUTEE` de `scene.py`) : 16 m derrière l'orc (15,5 pour `Fleau`). `Herse`, `Cage` et `Chute` : objectif à 7,4 m, champ vertical 46°, visée vers le bas de 13,5°, 13° et 9,5°. `Moulinet` et `Fleau` : 7,2 m, 50°, 8° et 6° vers le bas ; au choc du `Fleau`, 6° de plus de 5,1 à 7,4 s, sinon le bloc tombe au bord du cadre. Dans `Chute` elle remonte de 5,5° avec les blocs levés, puis descend de 7,5° avec sa tête ; elle ne vient pas plus près que y = -27,5 (son recul s'arrête là quand l'orc court entre les jambes), sinon le géant lui tombe dessus.
- **Vitesse de l'orc** : les fuites montrées sont faites à 4,89 m/s, sans esquive ni sort de déplacement. Si elle change, refaire les temps de `TRAJET`.
- **Blocs** : ils touchent avec leur vraie forme, pas une boule. Dans `Chute`, l'orc enjambe la chaîne posée au sol : elle ne le bloque pas.
- **Sons** : rien n'est fait.
