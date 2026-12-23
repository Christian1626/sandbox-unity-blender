# Savoir-faire : sons

Armes, pas, cris, ambiance sonore. Lire d'abord [general.md](general.md).

## Règles demandées par l'utilisateur

| Règle | Vaut pour | Vient de |
|---|---|---|
| Des sons réalistes, à partir de vrais enregistrements. Ni « arcane », ni cartoon. | armes, impacts, ambiance | lames, 2026-12-22 |
| Rien de pénible à écouter en jouant longtemps. | tous les sons | premiers sons, 2026-12-22 |
| Pas de nappe métallique en fond. | ambiance | première brume sonore, refusée |
| L'ambiance va avec le lieu : nuit, brume, bois mort. | ambiance | 2026-12-22 |
| Proposer 3 sons vraiment différents, sur une page où tout s'écoute, avant d'intégrer. | tout nouveau son | lames et ambiances, 2026-12-22 |

## Pièges constatés

- **Cause du côté « arcane »** : des souffles ralentis et filtrés, presque rien au-dessus de 2 kHz. Partir d'une vraie arme et garder les aigus.
- **Fatigue** : varier hauteur et volume des pas et des coups, frottement de lame intermittent, au moins 10 s entre deux cris. La force vient du contraste, pas du volume.
- **Boucles** : fondre la fin dans le début, puis mesurer le saut.
- **Niveaux** : comparer en dBA entre versions. Les lames actuelles sont 5 à 9 dB au-dessus des anciennes.
- **Outil** : le Python fourni avec Blender a numpy, rien à installer.

## Recettes

### Lames de l'orc, Acier vibrant (validé le 2026-12-22, commit `a370b6b`)
- **Skills** : aucun installé. `earshot` et `real-sound` lus en ligne, jamais installés.
- **Sources** (CC0) : [armes médiévales, Still North Media](https://opengameart.org/content/medieval-sound-effects-weapon-textures) : sabre en base, dague et hache en appui ; [fantasy weapons and apparel](https://opengameart.org/content/fantasy-weapons-and-apparel-sfx-library) : frémissement de métal après le passage.
- **Fabrication** : `../blender/orc_sons/scripts/lames.py`, jeu `3-Acier-vibrant`. Les prises d'origine étaient dans un dossier temporaire : les retélécharger dans `src/`.
- **Écarté** : Katana nu (sec, court), Lame lourde (hache et lance ralenties). WAV gardés dans `orc_sons/lames/`.
- **Refusé** : les premières lames, tirées du pack « swishes ».

### Ambiance Bois mort (validée le 2026-12-22, commit `a370b6b`)
- **Sources** (radio aporee, archive.org, domaine public ou CC0) : [forêt sous la tempête](https://archive.org/details/aporee_71025_82832) en base, [deux vieux arbres qui frottent](https://archive.org/details/aporee_64874_74915), [tronc de l'intérieur](https://archive.org/details/aporee_54310_62128).
- **Fabrication** : `../blender/orc_sons/scripts/ambiances.py`, fonction `bois`. Boucle de 90 s ; grincements ralentis pour donner un plus gros tronc.
- **Écarté** : Orage au loin, Nuit calme (gardés dans `orc_sons/ambiances/`), vent de plaine, sous-bois de nuit.
- **Refusé** : brume de nuit (fond métallique), puis ressac sous la roche, gardé un temps et remplacé.

### Pas, voix et impacts (2026-12-22, commit `863bd7c`, par Copilot)
- **Références** : les trois clips Lost Ark du combo, pour l'énergie des coups.
- **Sources** (OpenGameArt) : pas, [footsteps leather cloth armor](https://opengameart.org/content/footsteps-leather-cloth-armor) ; frottement, [pings and metal filing](https://opengameart.org/content/31-pings-and-metal-filing-sounds) ; bois, [75 breaking falling hit](https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx) ; voix de guerrier, [male grunt yelling](https://opengameart.org/content/male-gruntyelling-sounds) ; voix d'ogre, [RPG sound pack](https://opengameart.org/content/rpg-sound-pack).
- **Fabrication** : `Sons.cs`, calé sur l'image V du combo.

### Reste à faire
- Sons propres à l'Écorcé : il emprunte l'impact sur bois, `06-Lame-Revers` (ancien son, côté « arcane ») et la voix d'ogre.
- Musique qui monte avec les morts : idée de l'utilisateur, 2026-12-22, pas commencée.
