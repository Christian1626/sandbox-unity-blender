# Acte 1 jouable, étape 3 : les sorts en trois niveaux

> Suite de `2026-12-28-acte1-jouable-2-lac.md`. Conception : `../specs/2026-12-28-acte1-jouable-design.md`, tableau « Cartes et niveaux ».

**Départ :** remarque de l'utilisateur, « ce qui est bizarre c'est qu'on peut directement choper la tornade alors que je pensais que c'était plutôt le troisième niveau du tourbillon ».

## Fait

- [x] `Partie.Palier(i)` : niveau d'un sort au lancer. Toujours 3 en jeu libre, qui garde donc tous ses effets.
- [x] Tirage (`Partie.Tirer`) : nouveau sort ou niveau suivant. Le niveau III ne vient que d'une élite, qui en propose toujours un si c'est possible. L'attaque II est toujours proposée tant que l'attaque est au niveau I. Une amélioration d'un sort au niveau I est toujours proposée s'il y en a un.
- [x] Tornade, Salve, Acier, Colosse, Lien, Cri (I et II).
- [x] Cartes : une phrase par niveau, et le titre « Tourbillon » avant le niveau III.
- [x] Lien III : un coup sur un monstre lié touche tous les autres, une fois par coup, et les liés prennent 50 % de plus. Un gros qui survit reste attaché.
- [x] Cœurs de racines : la portée compte les troncs, sinon l'orc frappait dans le vide derrière l'un d'eux.

## Vérifié

- 96 000 tirages : aucun doublon, aucun niveau sauté, aucun niveau III hors élite.
- Lien III sur cinq gros côte à côte : 3,29 de vie, puis 2,44 ou 1,60 après le premier passage ; tous restent liés.
- App : tous les contrôles passent, aucune erreur ; cartes regardées à l'écran.

## Reste

- Cri III (« les petits éclatent ») : trois aspects à proposer. En attendant, le Cri s'arrête au niveau II.
- Le verdict de l'utilisateur en jeu, Windows, le temps d'une image avec les cœurs et 50 monstres.
