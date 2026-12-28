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
- Aspect de la barre, des cartes, des racines et de l'élite : trois maquettes, choix de l'utilisateur.

## Tâches

- [ ] **1. Taille et vie du monstre** (`Ecorce.cs`, `Orc.cs`, sorts, `Orbe.cs`)
  - `Ecorce.H` (mètres), `Ech = H / 2.3`, posés par `Naitre` ; tout ce qui était en mètres fixes suit `Ech`.
  - `bool Tient(float force, Vector3 sens, Vector3 point)` : retire `force × h³` ; vrai s'il reste de la vie (recul, éclats, entaille). Appelé en tête de `Trancher`, `Souffler`, `Bruler`, `Prendre`, avec un paramètre `force` en coups d'épée.
  - `bool Deja(int passe)` : un même coup ou sort ne touche un monstre qu'une fois.
  - Essai `vies` : coups pour tuer 0,9 m et 2,3 m, à 0,75 / 1,1 / 1,5 m : 1/8, 1/3, 1/1.
- [ ] **2. Brume, sol, poussière** : le sillage, l'ombre, la fumée des yeux et les âmes suivent la taille du monstre ; sillages superposés bornés.
  - Essai : même image du jeu libre avant et après ; 30 petits autour de l'orc, pas de nappe blanche.
- [ ] **3. La partie** (`Partie.cs`, `Orc.cs`, `Sorts.cs`, `Fil.cs`, `Arene.cs`)
  - `Partie.En`, `Sait(int sort)`, `Coups`, `Gagner(float part)`, `Tuer(Ecorce)`, `Tomber()`, `Recommencer()`, `Basculer()`.
  - Foule : 30 présents, 3 grands, le reste petit, sortis de l'eau à quelques mètres.
  - Essai `partie` : la barre monte de la bonne part, la taille suit, carte à 50 % et à 100 %, mort puis départ à 0,75 m sans cartes.
- [ ] **4. Racines** (`Racines.cs`, `Acte1.cs`) : `Fermer()`, `Frapper()`, `Ouvrir()`. Essai : ni l'orc, ni un monstre, ni le surf ne passe tant que c'est fermé ; un coup à barre pleine ouvre pour de bon.
- [ ] **5. Élite** : une au lac, vie doublée, attend à sa place, revient à sa place si on la laisse.
- [ ] **6. Cartes** (`Cartes.cs`) : jeu arrêté, trois cartes, souris ou 1, 2, 3. Essai dans l'application avec de vraies touches.
- [ ] **7. Aspect choisi** par l'utilisateur, puis relecture des images, mesures, application Mac, carnet, images rangées.

## À surveiller

- Une carte gagnée pendant un sort tenu, une pause, l'image blanche du 3ᵉ coup, ou deux cartes d'un coup.
- La mort pendant le surf, la tornade ou le lien ; la mort avec une carte en attente.
- Un monstre né derrière les racines ; l'orc collé aux racines quand elles s'ouvrent.
- Un lié qui survit au coup qui court le long du fil.
- J, Page haut et Page bas en pleine partie.
