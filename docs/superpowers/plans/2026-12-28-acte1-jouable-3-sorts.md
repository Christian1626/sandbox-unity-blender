# Acte 1 jouable, étape 3 : les sorts en trois niveaux

> Suite de `2026-12-28-acte1-jouable-2-lac.md`. Conception : `../specs/2026-12-28-acte1-jouable-design.md`, tableau « Cartes et niveaux ».

**Départ :** remarque de l'utilisateur, « ce qui est bizarre c'est qu'on peut directement choper la tornade alors que je pensais que c'était plutôt le troisième niveau du tourbillon ».

## Fait

- [x] `Partie.Palier(i)` : niveau d'un sort au lancer. Toujours 3 en jeu libre, qui garde donc tous ses effets.
- [x] Tirage (`Partie.Tirer`) : nouveau sort ou niveau suivant. Le niveau III ne vient que d'une élite, qui en propose toujours un si c'est possible. L'attaque II est toujours proposée tant que l'attaque est au niveau I. Une amélioration d'un sort au niveau I est toujours proposée s'il y en a un.
- [x] Tornade, Salve, Acier, Colosse, Lien, Cri.
- [x] Cartes : une phrase par niveau, et le titre « Tourbillon » avant le niveau III.
- [x] Lien III : un coup sur un monstre lié touche tous les autres, une fois par coup, et les liés prennent 50 % de plus. Un gros qui survit reste attaché.
- [x] Cœurs de racines : la portée compte les troncs, sinon l'orc frappait dans le vide derrière l'un d'eux.

## Le Cri, redéfini le 2026-12-29

« ajouter un silence de zone sur le cri rang 1 qui dure 5 secondes avec déjà une grande portée […], le rang 2 embrase les ennemis et le rang 3 tout ce qui est proche prend une grosse déflagration. Les grands plient et reculent sans mourir s'ils ont encore beaucoup de vie. »

- Portée des trois niveaux : 20 m à 0,75 m de haut (celle de l'ancien niveau II). Déflagration : 4 m, elle grandit avec lui.
- I : les sorts en cours cassent, plus aucun pendant 5 s. Signe : la flamme froide des lanceurs est soufflée, puis revient.
- II : 4 s de feu, 0,5 à 0,85 coup d'épée en tout. Les petits en meurent, un grand perd environ 10 % de sa vie.
- III : 3 coups d'épée d'un seul tenant. Un grand intact garde environ la moitié de sa vie.
- Recharge : 8, 12 puis 16 s. L'élite qui attend à son poste n'est pas réveillée. Les cœurs de racines n'y sont pas sensibles.
- Jeu libre inchangé.

## Vérifié

- 96 000 tirages : aucun doublon, aucun niveau sauté, aucun niveau III hors élite.
- Lien III sur cinq gros côte à côte : 3,29 de vie, puis 2,44 ou 1,60 après le premier passage ; tous restent liés.
- App : tous les contrôles passent, aucune erreur ; cartes regardées à l'écran.
- Cri I, 48 petits dont 14 lanceurs : 4 sorts en cours avant, 0 pendant 5 s, 3 de nouveau à 5,3 s. Cri III, cinq grands : 3,29 de vie, 1,59 après la déflagration, tous debout ; ceux qu'on avait affaiblis meurent.

## Reste

- Le verdict de l'utilisateur en jeu, Windows, le temps d'une image avec les cœurs et 50 monstres.
