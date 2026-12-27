# Outils communs des monstres de l'acte 1

Un monstre = un dossier `<nom>/` à côté de `commun/`, avec `scripts/`, `ref/` (et `SOURCES.md`), `travail/`, `rendus/`. Partir de `rodeur/scripts/` : le copier et changer ce qu'il contient.

| Fichier | Rôle |
|---|---|
| `formes.py` | volumes : `lame` (éclat de bois ou d'os), `plaque` (os taillé), `tube`, `coque`, `os_long`, `faisceau` (membre en écorce : longs brins serrés, `eclats` courts posés dessus), `racine` (mousse, radicelles), `ronce`. Chaque pièce est fermée et porte ses poids d'os. |
| `matieres.py` | bois, charbon, os, griffe, mousse, œil, cœur ; `materiaux(noms, yeux=, coeur=)` reçoit la place des pupilles et du centre du cœur ; `cuire` écrit Couleur, Normale, Masque |
| `squelette.py` | `membre` (bras ou jambe de deux os, plié vers un pôle), `Pistes` (clés), `foulee` (un pied sur un cycle, sans glissement), `Chaines` (queue, touffes, lambeaux sur ressorts), `clip` (écrit une action, ferme la boucle) |
| `apercu.py` | fond, lumières, caméra, rendu rapide (EEVEE) ou soigné (Cycles) |
| `planche.py` | maquette contre rendu au même cadrage ; planche d'images d'un clip |
| `jeu.py` | maille à 4 os par sommet, atlas, clips, cuisson, puis `<Nom>.blend` final ; essai d'export FBX sans chemin local |
| `mesures.py` | os qui se retournent, glissement des pieds, sol, boucle, faces retournées, membres qui se croisent |
| `scene.py` | le `.blend` final à côté de l'orc, lune et brume du jeu (`decor.py` de l'Écorcé), caméra du joueur ou caméra qui suit |

## Ce que donne un monstre

- `scripts/modele.py` : `NOM`, `DETAIL` (place dans l'atlas par début de nom d'os), `construire()`.
- `scripts/rig.py` : `OS` {os: (parent, tête, queue)}, `squelette()`, `chaines()`, `GROUPES` et `VOISINS` pour les mesures (les pieds s'appellent `patte...`). Il faut les os `coeur`, `oeil_L` et `oeil_R` : la lumière et les yeux du jeu s'y accrochent, les os des yeux pointent vers l'extérieur. L'échelle de `coeur` est animée : le cœur brille quand il gonfle.
- `scripts/clips.py` : `CLIPS` {nom: (pose, durée, boucle, vitesse, cœur, queue)}, `ecrire_clips(armature)`. Durées en nombre entier d'images à 60 par seconde. `PLACE` {nom: (x, y, angle)} dit où le poser devant l'orc pour `scene.py`.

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
