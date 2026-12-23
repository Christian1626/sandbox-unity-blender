# Carnet de savoir-faire : conception

Date : 2026-12-23. Statut : validé par l'utilisateur le 2026-12-23.

## But

Une correction donnée sur un asset vaut pour les suivants, sans avoir à la redire. Pour chaque élément réussi, on sait avec quoi il a été fait (skills, références, sources, scripts), pour repartir de là.

Réussi si une nouvelle session, à qui on demande « fais la course d'un nouveau monstre », cite d'elle-même les bonnes règles et la recette la plus proche avant de commencer.

## Constat

- Les corrections sont dispersées : mémoire de Claude pour `blender`, mémoire de Claude pour `unity-blademaster`, skill `vfx-combat-lostark`, historique de Copilot. Aucun agent ne voit tout.
- Seuls les VFX du combo ont une liste de références gardée (`vfx-combat-lostark/references/sources.md`).
- Pour les autres éléments, les skills et les pages lues se retrouvent dans les conversations passées.

## Approches étudiées

1. **Carnet dans le projet (retenue).** Lu par tous les agents, suivi par git. Limite : propre à ce jeu.
2. Vault séparé, hors du projet. Utile à partir de plusieurs jeux, mais fait pour chercher, pas pour appliquer.
3. Un skill par métier. Se charge tout seul, mais pas à coup sûr, et le dossier des skills n'est pas dans git.

L'utilisateur a complété le besoin (se souvenir des skills et des références), puis validé l'approche 1.

## Contenu

```
savoir-faire/
  general.md      vaut pour tout asset : style, vérification, avant/après, caméra du jeu
  modeles.md      personnages, monstres, armes, cheveux, matières
  animations.md   marche, course, attaques, réactions
  vfx.md          coups, traînées, impacts
  sons.md         armes, pas, cris, ambiance sonore
  ambiance.md     décor, sol, brume, lumière, couleurs
```

Chaque fichier a deux parties.

**Règles** : ce qu'il faut toujours faire ou éviter. Un tableau « Règle, Vaut pour, Vient de ». Les demandes de l'utilisateur sont séparées des pièges constatés par les agents.

**Recettes** : comment chaque élément validé a été fait.

```
### Marche et course de l'orc (validé le 2026-12-22)
Skills     : animation
Références : captures de mouvement CMU (foulées réelles) ; articles sur le cycle de course
Sources    : foulees_ref.json
Fabrication: blender/orc_blademaster_opus_unity/scripts/locomotion.py, puis anim.py
Refusé     : première course, genoux levés ; première marche, trop lente
```

« Références » dit aussi ce qui a été pris de chacune, quand on le sait. « Sources » donne la licence pour les textures et les sons.

## Ce que fait l'agent (à écrire dans `AGENTS.md`)

1. **Avant** de créer ou modifier un asset : lire `general.md` et le fichier du métier. Prendre la recette la plus proche : charger les mêmes skills, repartir des mêmes références et des mêmes scripts. S'en écarter est permis, en disant pourquoi.
2. **Pendant** : noter les skills, pages, clips, textures et sons vraiment utilisés.
3. **À chaque correction de l'utilisateur** : écrire la règle tout de suite, avec « Vaut pour », et la citer en une ligne dans la réponse pour qu'il puisse la corriger. Si une règle existante est contredite, la modifier au lieu d'en ajouter une deuxième.
4. **Avant de montrer** : reprendre les règles une par une et corriger ce qui ne passe pas.
5. **Après validation** : écrire ou compléter la recette, dans le même commit que l'asset.

## Premier remplissage

À partir des mémoires, du skill VFX et des conversations de Claude et de Copilot. Éléments : orc (v1, v2, v3 avec cheveux et matières), lame Tryndamere, Écorcé, marche et course, combo de trois coups, VFX du combo, combat démesuré, traînée au sol, brume, ambiance lune et sol, sons.

N'écrire que ce qui est retrouvé. Un skill chargé ou une page ouverte ne prouve pas qu'ils ont servi : sans preuve, marquer « consulté ».

## Contraintes

- Le dépôt GitHub est **public** : pas de nom ni d'information personnelle, pas d'image ou de vidéo tirée d'un jeu, seulement des liens et des descriptions.
- Règles courtes. Un fichier qui dépasse environ 150 lignes est à élaguer.
- Pas de double : `vfx.md` renvoie vers `vfx-combat-lostark` pour les réglages détaillés et n'ajoute que ce qui y manque.
- Les mémoires de Claude restent en place et pointent vers le carnet. Les nouvelles corrections vont dans le carnet.
- La page d'historique garde son rôle : montrer l'évolution. Le carnet dit comment refaire.

## Hors périmètre

- Vault perso pour plusieurs jeux : au démarrage d'un deuxième jeu.
- Capture automatique le soir et rappel automatique par hook : seulement si le carnet est oublié en pratique.
- Mettre le dossier des skills dans git : à décider à part.

## Choix faits par l'agent

- Six fichiers par métier plutôt qu'un seul, pour ne lire que l'utile.
- Un `AGENTS.md` d'une ligne dans `../blender`, qui renvoie vers le carnet, car une partie du travail démarre de là.

## Vérification

Ouvrir une session neuve de Claude, puis une de Copilot, demander seulement le plan pour « la marche et la course d'un nouveau monstre bipède », et contrôler que chaque plan cite les règles de locomotion et la recette de l'orc. Même contrôle avec « un nouvel effet de coup d'épée ».
