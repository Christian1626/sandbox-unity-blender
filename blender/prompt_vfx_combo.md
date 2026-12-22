/vfx-fx Ajoute au combo du Maître des Lames des VFX spectaculaires, dans l'esprit des compétences de mêlée de Lost Ark : semi-réaliste, sombre, dense, très lisible, avec une montée en puissance sur trois coups et une fin qui fracasse le sol.

## Source et sortie

- Source : `orc_blademaster_opus_anim/Maitre_des_Lames_anim.blend` (Blender 5.2, 30 i/s), action `AN_Orc_Attack_Combo`, images 0 à 65. Ne modifie jamais ce fichier ni les clés de l'action.
- Travaille dans un nouveau dossier `orc_blademaster_opus_vfx/`, sur une copie du `.blend`.
- Passe par le MCP Blender. Si le Blender ouvert contient une scène non enregistrée, sauvegardes-en une copie avant de charger la tienne.
- Cible : vidéo rendue dans Blender avec EEVEE. Pas d'export moteur.
- Effets originaux : reprends l'énergie et la lisibilité du genre, sans copier une compétence existante.

## Arme

- Le sabre est une arme lourde à deux mains : lame de 1,44 m (au lieu de 1,01), élargie 1,75 fois et épaissie 2,2 fois, poignée de 0,67 m, longueur totale 2,31 m. La main droite tient le milieu du manche, la gauche se place dessous.
- Action `AN_Orc_Attack_Combo_2M` : même combo, deux mains sur le manche pendant les frappes (A8-13, A23-28,5, A36,5-55), une seule entre les coups. Seuls les bras changent.
- Ces deux changements vivent dans la copie VFX. Le fichier source garde l'ancien sabre.

## Skills

`vfx-fx` pour la méthode, puis `geometry-nodes` (rubans, éclats), `materials` (shaders d'énergie), `compositing` (bloom, choc) et `camera-cinematography` (secousse). Si tu t'écartes d'une règle, dis laquelle et pourquoi.

## Direction artistique

- **Hiérarchie** : chaque coup a un élément principal (l'arc), un secondaire (étincelles, onde) et un détail (braises, poussière). Un seul point focal par image.
- **Crescendo** : coup 1 vif et fin, coup 2 large et circulaire, coup 3 énorme. Le coup 3 doit écraser les deux autres. Si tout est au maximum, rien n'impressionne.
- **Valeurs d'abord** : cœur presque blanc, corps saturé, bord sombre et déchiqueté. L'effet doit se lire en niveaux de gris.
- **Matière** : textures rugueuses et étirées dans le sens du mouvement, bords mangés par le bruit. Pas de dégradé lisse, pas de tube néon, pas de fondu d'opacité uniforme.
- **Rythme** : apparition en 1 à 2 images, disparition longue et douce. Un creux sombre juste avant le gros impact.

| Rôle | Couleur | Usage |
|---|---|---|
| Cœur | `#FFF6DC` | centre de l'arc, flash, 10 % de la surface au plus |
| Chaud | `#FFB52E` | étincelles, fissures fraîches |
| Corps | `#FF4A14` | masse de l'arc |
| Bord | `#B0102A` | bord érodé, braises en fin de vie |
| Ombre | `#1A070C` | fumée, traînée sombre derrière l'arc |
| Accent | `#59E0FF` | coup 3 seulement, éclairs fins, moins de 3 % de la surface |

Mets toute la palette dans un seul groupe de nœuds `NG_FX_Palette` (entrée 0 à 1, sortie couleur), utilisé par tous les matériaux : changer d'élément doit se faire à un seul endroit.

## Scène et caméra

- Le décor beige actuel tue les effets lumineux. Monde presque noir bleuté, sol de dalles de pierre sombres (disque de 14 m, matériau procédural mat), lumière principale baissée, contre-jour renforcé. L'orc reste lisible sans aucun effet.
- `CAM_vfx`, plongée d'ARPG : 40 mm, visée (-0,15 ; -2,05 ; 1,38), à 12,5 m, inclinée de 32°. Ce cadrage contient l'arc du coup 3 et le cratère.
- EEVEE, transformation de vue `Standard` comme la source. Les couleurs viennent de la palette, pas d'une surexposition qui vire au jaune.
- Pas de flou de mouvement : déjà essayé, il efface la lame. Les arcs et les traînées le remplacent.

## Mannequins d'entraînement

Trois mannequins de bois et de paille identiques : poteau, buste, traverse pour les bras, tête. Hauteur 1,80 m, environ 0,22 m de rayon au buste. Modèle simple, lisible en silhouette, teinte paille claire pour ressortir sur le sol sombre. Pas de sang : bois, paille, poussière et braises.

| | Position (x ; y) | Coup | Contact | Réaction |
|---|---|---|---|---|
| `FX_Dummy_01` | -0,40 ; -2,45 | 1 | A8,7, lame à 1,24 m | Tranché en diagonale. Le haut part vers le haut et l'extérieur, en vrille. Les deux morceaux se consument en braises et ont disparu à V30 : l'orc retombe ensuite à cet endroit. |
| `FX_Dummy_02` | 0,80 ; -2,80 | 2 | A24, lame à 1,55 m | Tête tranchée net, projetée vers +x. Le reste vacille, puis le coup 3 le souffle et le consume. |
| `FX_Dummy_03` | 0,00 ; -3,65 | 3 | A47,3 à 49, de haut en bas | Fendu en deux dans la hauteur. Les moitiés s'écartent à gauche et à droite sous l'explosion, puis se consument avant V85. |

- Le plan de coupe est celui de la vraie lame au contact, pas un plan approximatif. Trait de coupe incandescent, refroidi en 10 images.
- Aucun mannequin ne bouge avant d'être touché ou soufflé. La lame n'en traverse aucun en dehors de son contact prévu.
- Mouvements calculés et clés posées, sans simulation à mettre en cache.

## Retemporisation (arrêts sur impact)

> Remplacé : ces arrêts rendaient le combo saccadé. La version retenue ralentit sans figer, voir le skill `vfx-combat-lostark` et `RYTHME` dans `orc_blademaster_opus_vfx/scripts/blocage.py`.

Anime `strip_time` (`use_animated_time`) sur la piste NLA du combo, en linéaire. L'action reste intacte. **A** = image de l'action, **V** = image de la vidéo.

| V | 0 | 9 à 11 | 26 à 29 | 45 | 51 | 56 à 59 | 63 à 70 | 88 à 95 |
|---|---|---|---|---|---|---|---|---|
| A | 0 | 9 figé | 24 figé | 40 | 44 | 49 figé | 53 figé | 65 figé |

Durée totale : 96 images, 3,2 s. L'arc se fige avec la lame. Les étincelles, le flash, la secousse et la fumée continuent sur le temps vidéo : c'est ce décalage qui donne le poids.

## Déroulé (images vidéo)

| V | Moment | Ce qu'on voit |
|---|---|---|
| 0-6 | Armé 1 | Filets de braises aspirés vers la lame, le tranchant s'allume. Discret. |
| 7-13 | **Coup 1**, montant | Arc fin en diagonale. Le mannequin 1 est tranché, flash de contact à V9, 30 étincelles tangentes à la lame. |
| 13-21 | Relais | L'arc se déchire du début vers la fin. Les morceaux du mannequin 1 se consument en l'air. |
| 22-30 | **Coup 2**, tour complet | Grand arc horizontal sur presque 360°, deux couches décalées. Anneau de poussière au sol poussé vers l'extérieur. Le mannequin 2 perd la tête à V26, 60 étincelles. |
| 31-41 | Relais | Érosion de l'arc, fumée sombre qui tourne encore dans le sens du coup. |
| 38-49 | Charge | Anneau de poussière au décollage (V42). Énergie aspirée en spirale vers le sabre levé, éclairs d'accent, lueur qui pulse de plus en plus vite. |
| 50-51 | Creux | Lumière ambiante baissée de 40 %, particules presque immobiles. |
| 52-56 | **Coup 3**, vertical | Arc vertical massif, plus large que la lame, traînée sombre derrière. Le mannequin 3 s'ouvre de haut en bas. |
| 56 | **Impact** | Une seule image de choc en deux tons (silhouette noire, fond clair, traits radiaux). |
| 57-63 | Explosion | Flash, onde de choc au sol, dalles soulevées, 120 étincelles, 40 éclats de pierre, fissures incandescentes. L'onde souffle les restes des mannequins 2 et 3. |
| 60, 62, 64 | Réplique | Trois geysers d'énergie jaillissent des fissures, à 0,7, 1,35 et 2,0 m devant l'impact, de plus en plus hauts. L'orc reste genou fléchi juste derrière, à découvert. |
| 64-95 | Retombée | Éclats qui rebondissent, fumée basse, braises qui montent. Les fissures refroidissent : blanc, orange, rouge, noir à V90. |

## Couches à construire

Collection `COL_FX_Combo`, une sous-collection par coup. Noms `FX_[Coup]_[Couche]`.

1. **Rubans de lame.** Échantillonne la lame dans l'espace monde : sommets 945 (base) et 2939 (pointe) de `WP_Sabre`, longueur 1,44 m. La pointe parcourt plus de 4 m en une image : prends 16 sous-images au minimum, puis lisse par spline jusqu'à des segments de 5 cm. Un ruban à facettes est un échec. UV : U le long de la course, V de la base à la pointe.
2. **Fenêtres des rubans**, en images d'action : coup 1 de 7 à 10,5, coup 2 de 20 à 25, coup 3 de 45 à 49. N'utilise pas la vitesse seule comme déclencheur : la lame va aussi vite pendant le relais (65 m/s à A29) que pendant le coup 3 (64 m/s).
3. **Arcs exagérés.** Par coup, trois maillages en croissant issus du même tracé : fin (cœur), moyen (corps), large (bord sombre). Ils dépassent la pointe de 15 % au coup 1, 35 % au coup 2 et 55 % au coup 3.
4. **Shader d'énergie** partagé : deux bruits étirés qui défilent à des vitesses et échelles différentes, multipliés, puis envoyés dans la palette. Disparition par seuil d'érosion animé avec un liseré lumineux de 5 à 8 %. Un seul paramètre `progress` de 0 à 1 par arc. Matériaux en mode `BLENDED` : additif pour le cœur et le corps, alpha normal pour le bord sombre et la fumée.
5. **Étincelles** : éclats allongés selon leur vitesse, 0,2 à 0,5 s, taille, teinte et durée variables. Trajectoire calculée (position + vitesse × t + gravité), graine fixe, sans cache de simulation.
6. **Impact au sol**, centre (-0,10 ; -3,40 ; 0) : fissures ramifiées de 2,5 m au plus, plus longues vers -Y. 12 à 18 dalles irrégulières qui se soulèvent et basculent vers l'extérieur en 3 images, puis retombent en 10. Pas de cercle parfait.
7. **Onde de choc** : anneau au sol, de 0,3 à 2,5 m en 7 images, rapide puis freiné, épaisseur irrégulière.
8. **Fumée et poussière** : cartes texturées ou volumes courts, sombres, éclairés de l'intérieur par les fissures. Jamais devant le visage de l'orc.
9. **Lumières** : une lumière ponctuelle animée par coup, plus une dans le cratère. Elles doivent éclairer l'orc et le sol : c'est ce qui intègre l'effet à la scène.

## Caméra et post-traitement

- Secousse amortie, premier à-coup dans le sens de la frappe : 4 px au coup 1, 8 px au coup 2, 22 px au coup 3 (pour 1280 px de large), sur 5, 7 et 14 images. Bruit lissé, pas de tremblement aléatoire image par image.
- Focale : 40 à 41,5 mm de V44 à V55, 38,5 mm à V56, retour à 40 mm à V68.
- Compositeur (`scene.compositing_node_group`) : `Glare` en `Bloom` sur les hautes lumières. Flou radial et aberration chromatique de V56 à V60 seulement, centrés sur l'impact.
- Un seul flash plein écran dans toute la vidéo, à V56.

## Méthode

1. **Blocage** : retemporisation, caméra, décor sombre et effets et mannequins en aplats de couleur, sans texture. Rends une vidéo en basse définition et une planche de V6, 9, 12, 24, 26, 30, 41, 51, 54, 56, 57, 60, 64, 75 et 90. **Arrête-toi et attends mon accord.**
2. **Coup 3** complet en premier : c'est lui qui fixe le plafond d'intensité.
3. **Coups 1 et 2**, réglés en dessous.
4. **Lumières, caméra, post-traitement.**
5. À chaque passe, regarde la vidéo image par image autour des impacts, note les trois plus gros défauts, corrige-les et recommence tant qu'ils sont importants.

## Contrôles à mesurer, avec les chiffres

- Rubans : écart maximal entre le bord du ruban et la pointe réelle de la lame (moins de 2 cm), angle maximal entre deux segments (moins de 5°).
- Crescendo : part de l'image au-dessus de 80 % de luminance au pic de chaque coup. Repères à ajuster à l'œil : 3 %, 7 %, puis 25 % à V57, et moins de 5 % dès V66.
- Lisibilité : visage et buste de l'orc jamais masqués plus de 2 images de suite. Direction de chaque coup lisible sur une image arrêtée en niveaux de gris.
- Mannequins : images où la lame traverse chacun d'eux, à comparer au contact prévu. Aucune traversée par le corps de l'orc.
- Aucun effet ne sort brutalement : tout est à zéro à V95, sauf le sol fissuré et refroidi.
- Même image rendue deux fois : résultat identique (graines fixes).
- Animation de l'orc inchangée : écart de pose nul entre la source et la copie aux mêmes images d'action.
- Temps de rendu par image.

## Livrables

- `orc_blademaster_opus_vfx/Maitre_des_Lames_vfx.blend`, réglages exposés : palette, intensité et `progress` par coup.
- `previews/combo_vfx.mp4` en 1920 × 1080, 30 i/s, et `previews/combo_vfx_ralenti.mp4` à 25 % de la vitesse.
- `planches/` : images clés en couleur et en niveaux de gris, avant et après.
- Un court rapport : contrôles mesurés, défauts restants, écarts au prompt, modèle, effort, durée, tokens, coût. Laisse vides les mesures inconnues.
