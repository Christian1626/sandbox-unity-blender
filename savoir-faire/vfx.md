# Savoir-faire : VFX

Coups, traînées, impacts. Lire d'abord [general.md](general.md).

Réglages détaillés (palette, couches, chronologie, pièges Blender) : skill `vfx-combat-lostark`, dans `../blender/.claude/skills/`. Ce fichier n'ajoute que ce qui n'y est pas.

## Règles demandées par l'utilisateur

| Règle | Vaut pour | Vient de |
|---|---|---|
| Des effets très riches, façon Lost Ark : particules, shaders, lumières, plusieurs couches. Un dégradé lisse ou un aplat est trop pauvre. | tous les effets de combat | combo, 2026-12-21 |
| Aller voir les techniques sur internet et regarder les clips de référence image par image. | tout nouvel effet | combo, 2026-12-21 |
| Rien qui flotte en l'air sans raison : l'effet reste attaché à la lame ou au sol. | tous les coups | combat démesuré v1, 2026-12-22 |
| Pas de marque au sol sous le coup 2 (cercle de lave, rayures noires). | coup 2 | refusée le 2026-12-22 |
| Les dégâts suivent les effets : ce que le croissant, l'explosion ou la faille touchent meurt. | attaques à effet étendu | combat démesuré, 2026-12-22 |
| La lame ne traverse jamais un monstre sans le toucher : la zone de touche suit la taille visible de l'arme et du corps. | tout combat | 2026-12-22 |
| Quand la lame touche le sol, on doit le sentir : traînée, étincelles, poussière. | armes traînées | course, 2026-12-22 |
| Se déplacer dans la brume laisse un effet visible. | personnages et monstres | sillage, 2026-12-22 |
| Un effet au sol creuse le sol : vraie profondeur, parois de pierre, dalles cassées. Une image posée à plat fait « low quality ». | fissures, cratères, impacts au sol | failles de lave, 2026-12-23 |
| La lave reste bien lumineuse, vue de la caméra du jeu. | lave, braises, sol en feu | failles de lave, 2026-12-23 |
| Des bords nets, sans crénelage. | découpes et effets au sol | failles de lave, 2026-12-23 |

## Pièges constatés

- **Vu de dos, les rubans pointus se lisent comme des lames.** Rubans tournés vers la caméra, courts, bas, un seul élément principal par coup.
- **Couches anciennes** : cacher celles qu'une nouvelle remplace (`Effet.Taire`), sinon il reste des bouts d'arc coupés.
- **Défauts typiques à chercher en grand** : traînée qui survit au coup, losanges blancs près de la caméra, lame jaune et plate, éclairs qui visent le vide, pics de pierre en forme de lames.
- **Monter l'intensité ne rend pas l'effet plus fort** : tout vire au blanc.
- **Zone de touche** : elle faisait 34 cm de rayon et 1,95 m de haut, pour un monstre de 2,6 m. Passée à 60 cm et 2,5 m. Mesurer les contacts visibles ratés, coup par coup.
- **Première apparition** : un effet ou un monstre compilé au premier usage fige le jeu 1,5 à 2 s. Le préparer au démarrage (`Ecorce.Preparer`).
- **Relief au sol, vu à 16°** : des dalles trop hautes ou une faille étroite cachent la lave. Faille large, lave haute, bords bas.
- **Dents sur les bords d'un relief creusé** : avancer d'un texel au plus par pas, et ne pas dériver (`ddx`) une position déjà creusée.
- **Lave en filet de girafe** : un Voronoï régulier se voit. Tordre le motif et faire varier la largeur des veines.

## Recettes

### Combo de trois coups, version Blender (validé le 2026-12-22)
- **Skills** : `vfx-fx`, `geometry-nodes`, `materials`, `compositing`, `camera-cinematography` (demandés par le prompt) ; `vfx-stylise-blender-godot` chargé pour préparer le prompt.
- **Références** : trois clips Lost Ark donnés par l'utilisateur (Berserker Whirlwind et Crime Hazard, Slayer Final Blow), [gamevfxdb](https://gamevfxdb.com/clip/mm6Xog) et onze pages web. Ce qui a été pris de chacune : `references/sources.md` du skill.
- **Prompt réutilisable** : `blender/prompt_vfx_combo.md`.
- **Fabrication** : `../blender/orc_blademaster_opus_vfx/scripts/` (`effets.py`, `shaders.py`, `noeuds.py`). Pour un nouvel effet, repartir de là.
- **Refusé** : arcs en aplats, arrêts sur image à l'impact.

### Passage du combo dans Unity (commit `794bc3d`)
- **Skills** : `unity-export` ; `vfx-combat-lostark` consulté.
- **Fabrication** : `../blender/orc_blademaster_opus_unity/scripts/fx.py` écrit `fx.json`, `Construire.cs` en fait des prefabs. Aucune simulation : tout dépend de V, l'image de la vidéo (30 par seconde), donc pose, lame, son et effets restent calés.

### Combat démesuré (validé le 2026-12-22, commit `7eed263`)
- **Skills** : `vfx-combat-lostark`.
- **Références** : les mêmes clips Lost Ark, comparés aux captures du jeu.
- **Gardé** : croissant volant au ras du sol, double anneau de feu, charge (nuit assombrie, sol fissuré), explosion, faille avec geysers, monstres soufflés, caméra qui recule et bref ralenti, sons graves.
- **Fabrication** : `Assets/Orc/Scripts/Editor/Demesure.cs`, menu Orc > « 6 Demesure ». Met à jour `Combo.asset` sans toucher à la scène.
- **Refusé ou retiré** : croissants qui montaient dans le ciel, lame de feu géante, éclairs et boules de feu de la charge, marque au sol du coup 2.
- **Méthode de validation** : un interrupteur par retouche pendant l'essai, une page avant/après, puis retrait des interrupteurs.

### Lame traînée au sol (validée le 2026-12-22, commit `722ea97`)
- **Références** : image de Lost Ark donnée par l'utilisateur, personnage qui court avec sa lame à plat derrière lui.
- **Fabrication** : `Traine.cs` et `Traine.shader`. Sillon chaud qui refroidit, étincelles, éclats, poussière et lumière au point le plus bas de la lame.
- **Ce qui marche** : tout dépend de la vitesse réelle de la lame. Discret en marche, fort en course, arc de braise dans un virage.

### Mort d'un Écorcé (commit `a6c652b`)
- **Fabrication** : `Decoupe.cs` tranche le corps là où passe la lame, bras coupés à part, puis tout brûle en braises (`Ecorce.Mourir`, `Trancher`).

### Failles de lave creusées dans le sol (validées le 2026-12-23)
- **Skills** : aucun skill de VFX chargé.
- **Références** : [lave de Nature Manufacture](https://80.lv/articles/making-lava-for-games/) (croûte sombre, lueur dans les creux, roches réchauffées), [fissures à la Kingdom Hearts III](https://realtimevfx.com/t/how-would-you-do-this-vfx/2735) (parallaxe, refermer au lieu de fondre), [Diablo IV](https://news.blizzard.com/en-us/diablo4/23746639/diablo-iv-quarterly-updatedecember-2021) (effets éclairés par le décor), [impact au sol de Jenny Liu](https://80.lv/articles/powerful-impact-vfx-with-destruction-in-unreal-engine-5) (débris).
- **Fabrication** : `Editor/Crevasses.cs` cuit la carte de hauteur (cellules cassées, dalles soulevées) dans `Crevasse_Haut.asset` et `Crevasse_Champs.asset`. `Sol.shader` descend dedans, `Crevasse.hlsl` donne la chaleur et la lueur sur la pierre, `Crevasse.cs` anime. Menu Orc > « 6 Demesure ».
- **Blocs** : `blender/orc_blademaster_opus_unity/scripts/roches.py`, huit morceaux de dalle et un caillou. Script écrit sur le PC Windows : à recopier dans le dossier `../blender/` d'origine.
- **Remplacé** : fissures, lave et suie à plat, pics et dalles à facettes du troisième coup.
- **Essais écartés** : lave en filet régulier ; lave trop sombre et parois couleur liège ; faille étroite, invisible depuis la caméra du jeu.
- **Limites** : deux failles ouvertes au plus ; le tracé ne suit pas les joints des dalles ; pierre des blocs un peu floue de très près ; la charge garde ses fissures à plat.
- **Coût** : environ +1 à 2 ms par image en 1080p, faille ouverte, sur RX 6950 XT (même passage, avant et après fermeture, un autre jeu tournait).
