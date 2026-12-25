# Donjon « forêt puis forteresse » : ébauche

Date : 2026-12-25. Statut : **ébauche mise de côté**, ni validée ni planifiée.

## Ce que l'utilisateur veut

- Un vrai jeu, immersif et satisfaisant, et non une sandbox où l'on tape des monstres.
- Un donjon dehors, dans le style de WoW : linéaire, avec le choix des groupes à prendre.
- D'abord une forêt, ensuite une forteresse abandonnée. Un boss à la fin.
- Plusieurs types de monstres, qui ne meurent pas en un coup.
- Un décor ni vide ni chargé.

## Proposé par l'agent, pas encore accepté

```
 FORÊT                          FORTERESSE
                [B*]                               [E*]
[départ]──[A]──┬──────┬──[C]──[porte]──[D]──cour──┬──────┬──[F]──[BOSS]
               └─ronde┘                           └──────┘
 A, C, D, F : obligatoires      B*, E* : au choix      ronde : groupe qui patrouille
```

- Chaque groupe au choix donne un bonus jusqu'à la fin.
- Décor : milieu libre pour le combat, un grand repère par salle, rien de haut entre la caméra et l'orc, pas de plafond, pas de torches.
- Forêt : arche de racines géantes, squelette d'un cerf colossal, grand arbre mort devant la lune.

| Monstre | Ce qu'il fait | Réponse |
|---|---|---|
| Écorcé (existe) | griffe, en nombre | Cri, Tornade |
| Lanceur (existe) | tire de loin | Bande rouge |
| Soigneur | rend de la vie aux autres | Lien, le tuer en premier |
| Brute | grande, lente, coup énorme annoncé | surf |
| Garde (forteresse) | bouclier de face | le contourner |

- Points de vie pour les monstres et l'orc. 2 ou 3 coups pour un Écorcé, 2 ou 3 combos pour une brute. La découpe reste pour le coup fatal.
- La Veuve accompagne l'orc et le soigne, jouée par l'ordinateur.

## Ce qu'il faut changer dans le code

Aujourd'hui chaque coup et chaque sort passe par `Ecorce.Mourir`. L'orc n'a pas de points de vie.

## Questions ouvertes

- La Veuve accompagne l'orc, ou l'orc part seul et reprend de la vie en tuant ?
- Le boss : qui est-il, que fait-il ?
