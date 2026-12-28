# Roguelike « Démesure » : conception

Date : 2026-12-25. Statut : **à valider**, ni planifié ni construit. L'autre piste, le donjon, est dans `2026-12-25-donjon-ebauche.md`.

**Pour l'acte 1, tailles, combat et déroulé sont remplacés par `2026-12-28-acte1-jouable-design.md`.**

« (proposé) » marque ce que l'agent a avancé et que l'utilisateur n'a pas encore confirmé. Le reste vient de l'utilisateur ou a été accepté.

## But

Un roguelike très agressif, « wtf » et satisfaisant : on tue des monstres, la difficulté monte, l'orc grandit et devient de plus en plus fort. Du challenge : une partie ne se finit pas en une minute. On voit sa propre évolution dans le décor.

Pas pour l'instant : fusion de sorts (trop de combinaisons).

## La partie

La Lune s'est fêlée, sa lumière froide relève des Écorcés, la lame de l'orc la boit (proposé). La destination suivante se voit toujours au loin, énorme, puis paraît petite : château, montagne, ciel. Fin : **l'Acier géant fend la Lune, puis une seconde se lève.**

| Acte (durées proposées) | Durée | Taille | Gardien |
|---|---|---|---|
| 1. La forêt | 5 min | × 1 à 5 | le Brameur |
| 2. La forteresse | 7 min | × 5 à 8 | la forteresse, qui se lève en golem |
| 3. La montagne | 7 min | × 9 à 15 | un cerf colossal |
| 4. Le ciel | 5 min | × 20 et plus | la chose qui sort de la Lune |

**On construit d'abord l'acte 1 seul.**

## Acte 1

### Déroulé

1. **Ouverture.** Le Brameur bloque la porte du château, immense. On ne peut pas le blesser, il se moque de l'orc tout petit. (Proposé : la lame rebondit, il rit, d'une pichenette il l'envoie dans la forêt ; environ 10 s, qu'on peut passer, raccourcie ensuite ; au loin on le voit ricaner.)
2. **La forêt**, en boucle : trois clairières reliées par des sentiers, la porte toujours en vue. Des meutes sur les sentiers ; dans chaque clairière, une grosse vague ferme la sortie (proposé).
3. **On grandit un peu en tuant**, sans atteindre la taille du Brameur. Jusqu'à × 2,5, soit à la poitrine du Brameur.
4. **Retour à la porte**, combat contre le Brameur.
5. **Sa mort donne la vraie taille** (× 5). L'orc casse la porte facilement et entre dans le château. (Proposé : c'est l'orc qui rit.)

### Combat

- Au départ, seulement le **premier coup** de l'attaque de base.
- Les déblocages passent par des **cartes**, coups 2 et 3 compris. Jauge pleine : une carte parmi trois (proposé). Le Surf est proposé avant le Brameur (proposé).
- L'évolution des sorts par niveaux n'est pas décidée.
- La piétaille meurt en un coup, les coriaces en 3 à 5, le gardien est un duel d'environ 1 minute. Chaque touche se sent : recul, éclats d'écorce, entaille rouge. La découpe est pour le coup fatal.
- Vie (proposé) : une barre. Vide pendant l'acte 1, la partie est finie. Aux actes suivants, elle coûte un palier de taille.

| Adversaire (proposé) | Ce qu'il fait |
|---|---|
| Écorcé (existe) | marche et griffe |
| Rôdeur (nouveau) | petit, rapide, en meute, saute |
| Lanceur (existe), coriace | boule de lumière froide à distance |
| Écorce-dure (nouveau), coriace | avance sous les coups |

### Le Brameur (proposé)

Cerf d'écorce debout, environ cinq fois l'orc du départ (proportion acceptée). Charge qu'on esquive (un arbre percuté l'étourdit), balayage des bois, brame qui appelle une meute, tronc arraché à mi-vie.

### Décor

Ni vide ni chargé : milieu libre pour se battre, porte d'environ sept fois l'orc du départ, Lune fêlée derrière le château. Les arbres entre la caméra et l'orc s'effacent. Les tambours existants montent avec le massacre.

## Ce que le code demande

- Aujourd'hui, chaque coup et chaque sort tue (`Ecorce.Mourir`) : il faut des points de vie et une réaction sans découpe. L'orc n'a pas de vie.
- Le combo à trois coups doit pouvoir s'arrêter au premier, avec une reprise rapide. Ce premier coup, répété une minute, est à essayer en premier.
- `Colosse.Taille` agrandit déjà l'orc et sa lame.
- La caméra (16° de plongée) montre peu de ciel, la Lune de `Ciel.shader` est à environ 20°, la brume cache le lointain : à régler pour voir le château et la Lune.

## Approches écartées

1. Donjon à la WoW : mis de côté, pas abandonné.
2. Fusion de sorts, et « monstres projectiles » : non retenus.
3. Forêt sans fin : écartée pour un parcours avec une destination.

## Ordre de construction (proposé)

1. Dans l'arène actuelle : premier coup seul, vie, jauge, cartes, croissance.
2. La porte, la forêt et les clairières.
3. Les nouveaux monstres, puis le Brameur et l'ouverture.

## Laissé au réalisateur

Les nombres (vie, dégâts, jauge, vagues), à régler en jouant.
