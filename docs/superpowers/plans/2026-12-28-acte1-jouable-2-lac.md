# Acte 1 jouable, étape 2 : le lac jouable

> Suite de `2026-12-28-acte1-jouable-1-taille.md`. À exécuter tâche par tâche, cases à cocher.

**But :** une partie complète au lac noir : foule de petits Écorcés, orc qui grandit, cartes, élite, racines à trancher, mort et nouveau départ.

**Principe :** `Partie.cs` tient les règles (interrupteur, barre, niveaux, cartes gagnées, mort). Le monstre a sa propre taille et ses points de vie, comptés à un seul endroit, avant les quatre portes de sa mort. Les racines ne sont que des disques de plus parmi ce qui arrête les pieds.

**Conception :** `docs/superpowers/specs/2026-12-28-acte1-jouable-design.md`

## Contraintes

- Coup : `h³`. Vie : `0,27 × H³`, doublée pour l'élite. Petit Écorcé 0,9 m, Écorcé 2,3 m, orc de 0,75 à 0,90 m au lac.
- Parts de la barre : petit 1,5 %, grand 5 %, élite 25 %. Carte à la moitié, au bout, et à la mort de l'élite.
- Attaque niveau I : 1 coup, II : 2, III : 3 (seulement par une élite). Les autres sorts sont encore entiers.
- Le Surf est là dès le départ. La Bande n'est pas dans les cartes. Le soin d'essai et la touche T se taisent pendant une partie.
- Touche J : partie ou jeu libre. Le jeu libre reste celui d'avant, à l'image près.
- Performances : pas pires que `savoir-faire/performances.md`.
- Aspect de la barre, des cartes, des racines et de l'élite : trois maquettes. Choix du 2026-12-28 : cartes et barre en écorce et braises (A), racines et élite en pierre de lune (B).

## Tâches

- [x] **1. Taille et vie du monstre** (`Ecorce.cs`, `Orc.cs`, sorts, `Orbe.cs`)
  - `Ecorce.H` (mètres), `Ech = H / 2.3`, posés par `Naitre` ; tout ce qui était en mètres fixes suit `Ech`.
  - `bool Tient(float force, Vector3 sens, Vector3 point)` : retire `force × h³` ; vrai s'il reste de la vie (recul, éclats, entaille). Appelé en tête de `Trancher`, `Souffler`, `Bruler`, `Prendre`, avec un paramètre `force` en coups d'épée.
  - `bool Deja(int passe)` : un même coup ou sort ne touche un monstre qu'une fois.
  - Essai `vies` : coups pour tuer 0,9 m et 2,3 m, à 0,75 / 1,1 / 1,5 m : 1/8, 1/3, 1/1.
- [x] **2. Brume, sol, poussière** : le sillage, l'ombre, la fumée des yeux et les âmes suivent la taille du monstre ; sillages superposés bornés.
  - Essai : même image du jeu libre avant et après ; 30 petits autour de l'orc, pas de nappe blanche.
- [x] **3. La partie** (`Partie.cs`, `Orc.cs`, `Sorts.cs`, `Fil.cs`, `Arene.cs`)
  - `Partie.En`, `Sait(int sort)`, `Coups`, `Gagner(float part)`, `Tuer(Ecorce)`, `Tomber()`, `Recommencer()`, `Basculer()`.
  - Foule : 30 présents, 3 grands, le reste petit, sortis de l'eau à quelques mètres.
  - Essai `partie` : la barre monte de la bonne part, la taille suit, carte à 50 % et à 100 %, mort puis départ à 0,75 m sans cartes.
- [x] **4. Racines** (`Racines.cs`, `Acte1.cs`) : `Fermer()`, `Frapper()`, `Ouvrir()`. Essai : ni l'orc, ni un monstre, ni le surf ne passe tant que c'est fermé ; un coup à barre pleine ouvre pour de bon.
- [x] **5. Élite** : une au lac, vie doublée, attend à sa place, revient à sa place si on la laisse.
- [x] **6. Cartes** (`Cartes.cs`) : jeu arrêté, trois cartes, souris ou 1, 2, 3. Essai dans l'application avec de vraies touches.
- [x] **7. Aspect choisi** par l'utilisateur, puis relecture des images, mesures, application Mac, carnet, images rangées.

## À surveiller

- Une carte gagnée pendant un sort tenu, une pause, l'image blanche du 3ᵉ coup, ou deux cartes d'un coup.
- La mort pendant le surf, la tornade ou le lien ; la mort avec une carte en attente.
- Un monstre né derrière les racines ; l'orc collé aux racines quand elles s'ouvrent.
- Un lié qui survit au coup qui court le long du fil.
- J, Page haut et Page bas en pleine partie.

## Résultat (2026-12-28)

- Contrôlé dans une app construite, avec une souris et un clavier virtuels (`BancCartes.cs`, `unity-blademaster-evolution/2026-12-28_72_acte1-lac/outils`) : 19 contrôles sur 19, aucune erreur. Cartes à la souris et au clavier, deux cartes d'un coup, mort avec une carte en attente, mort pendant le surf, J, Page haut et Page bas.
- Un robot qui ne rate presque rien remplit la barre en 30 s environ. La durée pour un joueur reste à juger.
- Temps d'une image en 2560x1440 (éditeur, médianes, bruit de 1,5 ms) : 17,2 ms devant les racines, 17,4 sans elles ; 19,6 ms devant l'élite avec 30 monstres, 19,0 avec un Écorcé ordinaire sans anneau.
- Pas encore essayé : Windows, le lié qui survit au coup qui court le long du fil.

## Premier essai de l'utilisateur (2026-12-28)

« L'idée est pas mal. » Demandes, et ce qui a changé :

| Demande | Changement |
|---|---|
| Voir tout le temps les sorts et leurs touches, avec une autre couleur en recharge | rangée permanente sous la barre, orange prêt, gris en recharge ; la touche du sort est écrite sous sa carte |
| La barre se charge trop vite, les petits ne devraient presque rien rapporter | petit 1,2 → 0,2 %, gros 5 → 4 %, élite 25 → 20 % |
| Pas assez de monstres | 30 → 50 présents, 3 → 5 gros au plus |
| Les tirs suivent trop, même après une esquive | virage 34 → 12° par seconde, vitesse réduite avec la taille de l'orc, cible perdue dès qu'il glisse ; pendant l'esquive la boule passe au lieu d'éclater sur lui. Essai `lac_tir` |
| Reprendre de la vie, par exemple avec le Colosse | sous la pierre, chaque mort rend de la vie : petit 2,5 %, gros 12 %, élite 50 %. Essai `lac_vol` : 0,30 → 0,95 en une transformation |
| Des objectifs qui forcent à bouger | trois cœurs de racines, choisis par l'utilisateur, voir plus bas |

Trouvé en route : un gros monstre pouvait rester entre la caméra et l'orc (essai `lac_gros`) ; il fait maintenant le tour, comme les petits. Sur six parties du robot : vue cachée 0, 0 et 6 % des images, contre 0, 0 et 10 % avant ; cinq gros autour d'un orc immobile : 13 % contre 100 %.

Contrôles dans l'app : 19 sur 19. Temps d'une image, 30 puis 50 monstres, 1920x1080 : 25,5 à 26,3 ms puis 27,1 à 35,8 ms. Mesuré sur batterie, avec d'autres programmes en route : l'écart est utile, pas les valeurs. À refaire au calme.

## Les cœurs de racines (2026-12-28)

Choix de l'utilisateur : « on part sur les cœurs de racines », avec « un pop de gros mobs quand tue une racine », et une caméra qui recule plus loin.

- Règles dans `Coeur.cs`, branchées sur la lame et les sorts qui blessent. Le Cri, la Bande et le Lien ne leur font rien.
- Aspect : le cœur d'écorce, choisi par l'utilisateur parmi trois dessins (« ok pour le 2 »), modelé dans `blender/acte1_bois/scripts/coeur.py`. Il fait face au milieu du lac ; ses troncs arrêtent l'orc. Pas encore de son propre.
- Un monstre n'est plus dessiné quand la caméra est dans son corps : un gros remplissait l'écran.
- Recul maximal de la caméra : 16 → 28. Tourner la molette met fin à la vue d'ouverture, sinon la brume cache l'orc.
- Petit monstre : 0,2 → 0,1 % de la barre. Avec 0,2, les petits donnaient plus de la moitié de ce que rapportent les morts.
- Essais : `lac_coeurs` (le robot tranche les trois, sans mourir), `lac_sorts` (ce que chaque sort enlève à un cœur), `lac_zoom`, `lac_partie` (vie réelle). Un robot qui n'esquive jamais a tranché les trois cœurs en 46 s et rempli la barre à 97 % en 58 s, presque mort, avec les petits encore à 0,2 %.
- App : 27 contrôles sur 27, aucune erreur.
- Reste : les sons, Windows, le temps d'une image avec les cœurs.

## Deuxième essai de l'utilisateur (2026-12-29)

| Demande | Changement |
|---|---|
| Les petits doivent sortir en continu, même si on ne les tue pas ; s'il y en a trop, des lanceurs | 50 → 80 présents. Arrivée rapide (9 par seconde) tant qu'il y en a moins de 30, puis 1,7 par seconde. À partir de 34 petits au corps à corps, les suivants lancent et restent à distance. Ceux qu'il laisse derrière la caméra renaissent devant |
| Boules des petits | trois fois plus petites, sans lumière, 5 % de vie au lieu de 10, neuf en l'air au plus |
| On ne sent pas les coups sur un cœur, on ne voit pas son état | chaque coup arrache des plaques d'écorce, le bois à vif luit dessous ; le cœur se balance ; quatre grosses racines le tiennent et cassent à 20, 40, 60 et 80 % de vie perdue, et il s'affaisse. Deux sons plus graves, faits avec les enregistrements existants |
| Le cœur disparaît quand on passe derrière | il reste entier, avec une fenêtre douce devant l'orc. Il ne s'efface que si la caméra passe au travers |
| Tourbillon I trop court | 2 → 3,5 s |
| Cartes trop rouges | bois charbon, braises ambre, fissures éteintes sauf sur la carte visée |

- Essais ajoutés : `lac_fuite` (il court sans frapper : 32 petits à 6 s, 78 à 36 s), `lac_coups` (un cœur, coup par coup), `lac_derriere` (le cœur entre la caméra et lui).
- Trouvé en route : le ralenti de chaque coup se déclenchait à chaque morsure de la tornade et l'aurait rendue saccadée ; il ne joue plus que sur un vrai coup.
- Temps d'une image dans l'app, 1920x1080, qualité la plus haute, sur secteur : 22,5 à 25,5 ms avec 50 monstres, 28,2 à 28,8 ms avec 80.
- Reste : Windows, le verdict de l'utilisateur, un son propre aux cœurs.
