# Acte 1 jouable : grandir, foules, élites, sorts par niveaux

Date : 2026-12-28. Statut : validé le 2026-12-28, en construction sur la branche `acte1-jouable`. Remplace, pour l'acte 1, les tailles, le combat et le déroulé de `2026-12-25-demesure-design.md`.

« (proposé) » marque un choix de l'agent que l'utilisateur n'a pas confirmé un par un. Le reste vient de lui ou a été accepté. Tous les nombres sont des valeurs de départ, à régler en jouant.

## But

Un héros minuscule devant un château de géants. Il massacre des foules, grossit, devient plus fort, et la porte reste pourtant immense. Fun d'abord, et immersif : ce que le joueur comprend, il le voit dans le décor, pas dans un menu.

**À éviter :** un héros qui paraît grand devant la porte, même après le boss ; un couloir ; un dernier monstre à chercher ; une porte magique qui s'ouvre sans raison ; un boss tué en y courant tout droit.

**Pas dans ce travail :** le boss de l'acte et le Singe couronné (pas encore modélisés), l'Écorce-dure, les actes suivants, la fusion de sorts, un ultime, la progression de la Veuve de lune (touche V : elle garde tous ses sorts).

## Taille

Seul l'orc change de taille. Les monstres et le décor gardent la leur. La porte mesure 15,3 m.

| Moment | Orc | Porte |
|---|---|---|
| Départ, au lac | 0,75 m | 20 fois lui |
| Sortie du lac | 0,9 m | 17 fois |
| Sortie de l'ossuaire | 1,1 m | 14 fois |
| Sortie du champ des vaincus | 1,3 m | 12 fois |
| Sortie de la forêt de cendre, limite avant le boss | 1,5 m | 10 fois |
| Boss mort | 2,2 m, sa taille actuelle | 7 fois |

- Il grossit peu à peu, à mesure que la barre monte, jamais d'un saut (sauf à la mort du boss).
- Caméra, vitesse, pas, coups, portées, sorts, effets et poussière suivent sa taille. Le joueur le voit toujours aussi grand à l'écran : c'est le monde qui rapetisse.

## Combat

**Une seule règle : ses dégâts suivent son poids**, donc le cube de sa taille. Un coup vaut `h³`, un monstre a `0,27 × H³` points de vie (`h` et `H` : tailles en mètres).

| Coups pour tuer | Orc 0,75 m | 1,1 m | 1,5 m |
|---|---|---|---|
| Petit Écorcé 0,9 m, Rôdeur 1 m | 1 | 1 | 1 |
| Écorcé, Vaincu 2,3 m | 8 | 3 | 1 |
| Noyé 2,6 m | 12 | 4 | 2 |
| Boss, environ 10,5 m | environ 740 | 235 | 93 |

- **Les petits meurent en un coup dès la première seconde, en foule.** Les grands s'entaillent coup après coup.
- Une touche qui ne tue pas se sent : recul, éclats d'écorce, entaille rouge. La découpe est réservée au coup fatal.
- **Petit Écorcé** : l'Écorcé actuel réduit à 0,9 m (proposé). C'est une espèce à part, il ne grandit pas.
- **Sorts** : ils ne tuent plus d'office. Chacun vaut un nombre de coups d'épée, avec la même règle.
- **Élite** : un grand monstre, vie doublée (proposé), une seule par lieu, reconnaissable de loin. Facultative.
- **Foule** : environ 50 monstres présents au lac, dont 5 gros au plus (30 au premier essai : « pas assez nombreux », 2026-12-28), chaque mort est remplacé. Les touches B et N restent.
- **Mort de l'orc** (proposé) : vie vide, la partie est finie. Il se relève dans le lac, à 0,75 m, sans ses cartes. Aujourd'hui sa vie ne descend jamais à zéro.

## Un lieu : tuer, grossir, trancher

1. De grosses racines bouchent la sortie. Trop petit, sa lame rebondit dessus.
2. Chaque mort remplit la **barre de croissance** du lieu, jusqu'à 55 %. Le reste vient de l'objectif.
   **Au lac, trois cœurs de racines** (choisi le 2026-12-28) : ils battent loin les uns des autres et nourrissent les racines de la sortie. En trancher un, 10 coups d'épée au départ : 15 % de la barre, une carte, 35 % de vie, les monstres autour soufflés, puis des gros qui sortent de l'eau (3, 4 puis 5 ; moins s'il y en a déjà, pour ne pas dépasser 7, mais toujours 2 au moins). Les cartes de la barre passent donc aux cœurs ; celle de l'élite reste. L'objectif des autres lieux reste à choisir.
3. Barre pleine : il peut **trancher les racines lui-même, d'un seul coup**. Le passage reste ouvert.
4. Il part quand il veut, ou reste chercher l'élite. Sa taille ne monte plus avant le lieu suivant.

- Part de la barre : petit 0,1 %, grand 4 %, élite 20 %, cœur 15 %.
- La barre est une ligne fine sous la vie, dans le style du HUD « Le fil », avec un cran par cœur, qui s'allume quand il est tranché, et un au bout.

## Cartes et niveaux

Une carte se choisit parmi trois : nouveau sort au niveau I, ou niveau suivant. **Le niveau III ne vient que des élites.** Quatre lieux donnent environ 8 cartes par leurs objectifs (3 au lac) et 4 par les élites : de quoi monter au maximum l'attaque et trois sorts sur six.

| | Niveau I | Niveau II | Niveau III (élite) |
|---|---|---|---|
| Attaque, au départ | 1 coup | 2 coups | 3 coups, saut et explosion |
| Tornade | tourbillon de lame, court | épée en feu, petit tourbillon | tornade géante qui aspire |
| Salve | 1 croissant | 2 | 3 |
| Acier géant | 1 secousse | 2 | 3, puis fend le sol |
| Colosse | rien ne le repousse | brûle ceux qui le griffent | explose à la fin |
| Lien | attrape 3 monstres | 8 | chaque coup sur un lié touche tous les autres, et ils prennent 50 % de dégâts en plus |
| Cri | attire de loin et fait taire : plus aucun sort pendant 5 s | embrase aussi tous ceux qui l'entendent | grosse déflagration : ce qui est proche vole en éclats ; un grand plie et recule, sans mourir s'il lui reste beaucoup de vie |

- Le Surf est là dès le départ. La Bande rouge reste hors des cartes.
- Tant que l'attaque est au niveau I, son niveau II est toujours parmi les trois cartes (proposé).
- Si rien n'est au niveau II, la carte d'élite est une carte normale (proposé).
- Pendant le choix, le jeu s'arrête (proposé). Souris ou touches 1, 2, 3.

## Parcours

De grands espaces reliés par des passages étroits. On élargit sur les côtés seulement : aucun lieu ne bouge.

| Lieu | Largeur | Élite (proposé) |
|---|---|---|
| Lac noir | 60 m, inchangé | Écorcé, puis Noyé quand il est importé |
| *Gorge de racines* | passage | |
| Ossuaire | 22 m, devient 60 : on fait le tour de la cage thoracique | Écorcé |
| *Rivière de bois* | passage | |
| Champ des vaincus | 46 m, devient 90 | Vaincu |
| *Lisière* | passage | |
| Forêt de cendre | 50 m, devient 90 | Noyé, puis le Singe couronné quand il existe |
| *Allée des gardes* | passage, le pont des dernières retouches | |
| Porte | 26 m | fin provisoire |

- Dans un passage : quelques Rôdeurs seulement, on souffle. À sa sortie, le lieu suivant s'ouvre d'un coup, château au fond.
- **Fin provisoire** : une énorme vague devant la porte. Ensuite, retour au lac (proposé). Le boss la remplacera.

## Contraintes du code

- `Colosse.Taille` agrandit déjà le corps, et `Orc`, `Acier` et `Salve` la lisent. `Tornade`, `Lien` et `Sorts` (cri, surf) l'ignorent. Il faut une taille de base, multipliée par les 15 % du Colosse.
- Restent en mètres fixes : caméra (`Arene` : 9 m, visée à 1,75 m), vitesses (`vMarche`, `vCourse`), gabarit du `CharacterController`, portées des coups et des sorts.
- La mort passe par quatre portes : `Ecorce.Trancher`, `Souffler`, `Bruler`, `Prendre`. Les points de vie se comptent à un seul endroit, avant elles. `Retarder` et `Retenue` (Lien) comptent sur « touché = mort ».
- Brume, herbe et eau du lac sont réglées pour un orc de 2,2 m : à vérifier à 0,75 m, il ne doit pas s'y noyer.
- Le sol praticable vient de `Acte1.TABLE`, une chaîne de disques. Sol peint et forêt en découlent.
- Rôdeur, Noyé et Vaincu n'existent que dans Blender. `Ecorce.cs` porte à la fois le comportement et la découpe.
- Ne pas faire pire que les mesures de `savoir-faire/performances.md`.
- Jeu muet au lancement, touches des sorts dans `Raccourcis.cs`.
- Un interrupteur garde le jeu actuel, tout débloqué, tant que ce travail n'est pas validé.

## Approches

| Ordre | Pour | Contre |
|---|---|---|
| **A. Un lieu complet d'abord (choisi par l'utilisateur)** | on sait vite si c'est fun | seulement des Écorcés au début |
| B. Les monstres d'abord | variété tout de suite | dans un jeu où tout meurt encore en un coup |
| C. Le décor d'abord | beau rapidement | à refaire si les tailles changent |

Écartés aussi : agrandir les monstres avec le héros (on ne se verrait pas grossir) ; de petites clairières le long du couloir ; une forêt ouverte (gorge, rivière et allée perdraient leur effet) ; une sortie toujours ouverte (on arriverait trop petit au boss).

## Ordre de construction

Départ : `acte-1` avec `acte-1-retouches` fusionnée (sans conflit), sur une branche neuve. Chaque étape se joue et se juge avant la suivante, et a son propre plan.

1. **Taille.** Une touche d'essai passe l'orc à 0,75, 1,1, 1,5 et 2,2 m dans tout l'acte. Réussi si : la porte paraît immense à 1,5 m, les pieds ne glissent pas, coups et sorts touchent ce qu'ils montrent, l'orc se voit au lac.
2. **Lac jouable.** Points de vie, petits Écorcés, barre, croissance, racines, élite, mort, cartes. Les sorts y sont encore entiers. Réussi si : une partie au lac dure environ 1 minute et donne envie de recommencer.
3. **Sorts** en trois niveaux. Fait le 2026-12-28, et le Cri redéfini par l'utilisateur le 2026-12-29. Voir `../plans/2026-12-28-acte1-jouable-3-sorts.md`.
4. **Monstres** : import du Rôdeur, du Noyé et du Vaincu, après validation de leurs modèles.
5. **Grands espaces**, avec leurs racines et leurs élites.
6. **Fin provisoire** devant la porte.

## Laissé au réalisateur

Les nombres, la valeur de chaque sort en coups d'épée, les vagues. Pour l'aspect des cartes, de la barre, des racines, des élites et du Cri III : proposer trois maquettes et attendre le choix, comme le demande `savoir-faire/general.md`. Choisi le 2026-12-28 : cartes et barre en écorce brûlée et braises, racines et élite en pierre de lune. Reste le Cri III.
