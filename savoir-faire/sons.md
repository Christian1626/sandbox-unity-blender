# Savoir-faire : sons

Armes, pas, cris, ambiance sonore. Lire d'abord [general.md](general.md).

## Règles demandées par l'utilisateur

| Règle | Vaut pour | Vient de |
|---|---|---|
| Des sons réalistes, à partir de vrais enregistrements. Ni « arcane », ni cartoon. | armes, impacts, ambiance | lames, 2026-12-22 |
| Rien de pénible à écouter en jouant longtemps. | tous les sons | premiers sons, 2026-12-22 |
| Pas de nappe métallique en fond. | ambiance | première brume sonore, refusée |
| L'ambiance va avec le lieu : nuit, brume, bois mort. | ambiance | 2026-12-22 |
| Un son qui se répète à chaque mort ou à chaque coup ne doit pas tinter : ni note tenue, ni métal qui résonne. Répété vite, il devient une cloche. | morts, impacts, tout son joué en rafale | coup de tambour le plus fort de l'exemple de musique, 2026-12-24 |
| Proposer 3 sons vraiment différents, sur une page où tout s'écoute, avant d'intégrer. Sauf s'il laisse le choix du contenu, comme pour les ambiances de l'acte 1 : intégrer directement le meilleur. | tout nouveau son | lames et ambiances, 2026-12-22 ; acte 1, 2026-12-26 |
| Chaque lieu a sa propre ambiance sonore, et passer d'un lieu à l'autre ne s'entend pas : les sons glissent avec la position, sans coupure ni creux. | tout parcours, tout niveau | acte 1, 2026-12-26 |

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

### Musique de combat, tambours de guerre (idée validée le 2026-12-24)
- **Principe** : une jauge de rythme, pas un total. Chaque mort la remplit (+1, ou +1,5 à moins de 0,5 s de la précédente) ; après 3 s sans mort, elle se vide en 10 s. Tambour grave à 3, tambours rapides à 8, cors à 15, sur 18. Chaque mort joue aussi un tambour calé sur la double croche suivante ; plusieurs morts font un roulement.
- **Sources** (CC0) : [VCSL](https://github.com/sgossner/VCSL) et [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE), vrais tambours, bois, enclume, contrebasse et cuivres.
- **Fabrication** : `../blender/orc_sons/musique/outils/composer.py <dossier>` avec le Python de Blender. 112,5 à la noire, boucles de 8 mesures (17,07 s), les trois à la même longueur. Dans le jeu : `Musique.cs`, sons dans `Assets/Orc/Resources/Musique/`, touche M pour couper.
- **Essais** : `outils/spam.mjs` clique « Une mort » 7 fois par seconde sur la page d'écoute et enregistre : à relancer pour tout nouveau coup.
- **Pièges** : sans fenêtre active, Unity débranche le clavier (`InputSystem.EnableDevice` dans un test). `OnAudioFilterRead` à côté de l'`AudioListener` n'accepte aucune `AudioSource` sur le même objet. La jauge change un peu l'image (contraste, couleurs, lueur de la lame) : mettre `Musique.I.enabled = false` pour comparer deux captures.
- **Refusé** : une note de tuba et de trombone, plus un tambour de frein, dans les deux coups les plus forts : en rafale, on entendait une cloche.
- **Écarté** : morceaux tout faits en fondu ; battement de cœur et vent, sans musique.

### Rayon de la Veuve, Pierre de lune (choisi le 2026-12-24)
- **Sources** (domaine public ou CC0) : [galets roulés par la mer](https://archive.org/details/aporee_27992_32262) pour la charge et la tenue, [roche brisée](https://opengameart.org/content/breaking-rock) et [bloc déplacé](https://opengameart.org/content/moving-boulder) pour le tir et les pierres qui retombent, [vêlage de glacier](https://archive.org/details/noaa-pmel-acoustics-a53jd33calving-3x) et [foudre](https://archive.org/details/aporee_50432_57522) pour le grave.
- **Fabrication** : `../blender/orc_sons/rayon/rayon_sons.py`, fonction `pierre` ; prises d'origine dans `src/` à côté. Un seul clip de 5,4 s, calé sur l'horloge de `Rayon.cs` (tir à 0,62 s, fin à 2,80 s) : changer l'un oblige à refaire l'autre.
- **Présentation** : une vidéo du sort en combat, quatre pistes qui se changent pendant la lecture (`mixer.py`, avec l'ambiance et les impacts du jeu).
- **Écarté** : Glace du lac (le conseil de l'agent), Orage. Gardés dans `orc_sons/rayon/out/`.
- **Leçon** : le son choisi raconte la matière que l'on voit. Pierre qui s'arrache, éclate et retombe, donc la lune est faite de pierres qui font pareil.

### Le lien, Perles de bois (choisi le 2026-12-24)
- **Sources** (CC0, bibliothèques de sons de cinéma de l'USC sur archive.org) : [boules de billard, prises de très près](https://archive.org/details/SSE_Library_SPORTS) pour les perles ; [fouets et flèche dans du bois](https://archive.org/details/SSE_Library_WEAPONS), [claquement de fouet](https://archive.org/details/GOLD_TAPE_39_Miscellaneous) ; [branche](https://archive.org/details/Red_Library_Foley_Props_4) et [éclats de bois](https://archive.org/details/GOLD_TAPE_26_Crashes) pour les morts. Ces bibliothèques sont la meilleure source trouvée à ce jour.
- **Fabrication** : `../blender/orc_sons/lien/lien_sons.py`, fonction `perles` ; prises d'origine dans `src/` à côté. Seize clips courts, un par événement, dans `Assets/Orc/Resources/Lien/`, joués par `Sons.cs` sur douze canaux à part : le sort change de durée selon le joueur, un clip unique se décalerait.
- **Calage** : le collier claque à 0,53 s du clip `retour`, les perles mettent 0,58 s à revenir. Changer leur vol oblige à changer ce retard.
- **Contrôle** : `controle.py` mesure si une rafale tinte, avec la cloche refusée comme témoin, les niveaux en dBA et l'écart de timbre entre propositions. Sous 2 dB d'écart moyen, trois propositions se ressemblent : les refaire.
- **Écarté** : Cordage (corde tendue, amarre, arbalète), Étincelle (arcs électriques, trop d'aigus au premier jet). Gardés dans `orc_sons/lien/out/`.

### Ambiances des lieux de l'acte 1 (intégrées le 2026-12-26, commit `877b02b`)
- **Principe** : « Bois mort » reste sous toute la route ; une boucle par lieu par-dessus, et un son isolé de temps en temps, placé sur ce qui existe vraiment (bannière, porte, os). Contenu laissé au choix de l'agent ; acte 1 validé en entier, sans avis précis sur chaque son.
- **Passages** : la part de chaque lieu suit la position de l'orc, sur 60 m et en puissance. Les boucles ont des durées différentes et ne repartent jamais de zéro.
- **Sources** (domaine public ou CC0) : 25 enregistrements de radio aporee, des bibliothèques de l'USC et d'OpenGameArt, tous listés avec auteur et licence dans `../blender/orc_sons/acte1/SOURCES.md`.
- **Fabrication** : `prendre.py` (refuse toute autre licence), `lieux.py`, `encoder.sh`, `controle.py`, dans `../blender/orc_sons/acte1/scripts`. Dans le jeu : `Ambiances.cs`, sons dans `Resources/Ambiances`.
- **Écarté après mesure** : vent dans un tube (un moteur), vent de cheminée (une note tenue), vent sous une porte de cabane (un sifflement), corbeau ralenti (un chien).

### Reste à faire
- Sons propres à l'Écorcé : il emprunte l'impact sur bois, `06-Lame-Revers` (ancien son, côté « arcane ») et la voix d'ogre.
