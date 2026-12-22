# VFX du combo : suivi

Prompt : `prompt_vfx_combo.md`. Méthode, recettes et références : skill `vfx-combat-lostark`. Fichier : `Maitre_des_Lames_vfx.blend`. Tout se reconstruit avec `scripts/lisse.py` (`construire()`, seulement si les poses changent) puis `scripts/effets.py` (`construire()`), qui reprend le retiming, la caméra et les mannequins de `scripts/blocage.py` et les matières de `scripts/shaders.py`.

- [x] Arme à deux mains (`scripts/arme.py`) et action `AN_Orc_Attack_Combo_2M` (`scripts/deux_mains.py`)
- [x] 1. Blocage : validé
- [x] 2. Coup 3 complet : validé
- [x] 3. Coups 1 et 2 : effets validés en l'état
- [x] Enchaînement fluide entre les coups : validé
- [ ] 4. Lumières, caméra, post-traitement
- [ ] 5. Passes de correction, rendu 1920 × 1080, rapport

## Mesures du blocage

| Contrôle | Résultat |
|---|---|
| Ruban, écart à la pointe | coup 1 : 1,07 cm ; coup 2 : 0,96 cm ; coup 3 : 0,19 cm (limite 2 cm) |
| Ruban, angle entre segments | 3,4° au plus (limite 5°) |
| Lame dans les mannequins | seulement aux contacts prévus |
| Orc dans les mannequins | jamais |
| Tronc, tête et jambes par rapport au combo d'origine | écart 0,0 mm |
| Main gauche sur le manche | 1,3 cm d'écart au plus |
| Image au-dessus de 80 % de luminance | coup 1 : 0,9 % ; coup 2 : 2,8 % ; coup 3 : 5,2 % (repères 3, 7 et 25 %) |
| Même image rendue deux fois | identique (V57 et V64) |

## Mesures du coup 3 complet

| Contrôle | Résultat |
|---|---|
| Rubans, lame et corps dans les mannequins, pose | mêmes résultats que le blocage |
| Image au-dessus de 80 % de luminance | coup 1 : 0,9 % ; coup 2 : 3,0 % ; coup 3 : 23,4 % à V57 (repères 3, 7 et 25 %) |
| Même image rendue deux fois | écart de 1/255 au plus (V57 et V64), mesuré avant les dernières retouches |

Écart au blocage : caméra reculée de 12,5 à 13,6 m et visée relevée de 28 cm, pour que l'arc du coup 3 tienne mieux dans l'image.

## Enchaînement fluide

- `RYTHME` dans `scripts/blocage.py` : courbe de temps continue. Les impacts ralentissent la lecture, plus aucun arrêt sur image. Contacts toujours à V9, V26 et V56.
- `scripts/lisse.py` : action `AN_Orc_Attack_Combo_Lie`, copie du combo d'origine dont le haut du corps est lissé entre les contacts. Pieds, jambes et racine ne sont pas lissés. `AN_Orc_Attack_Combo_2M` est reconstruite dessus.
- Vidéo en 60 i/s. Le ralenti est à 50 %, sans image répétée.
- Version précédente gardée : `Maitre_des_Lames_vfx_avant_fluide.blend`.

| Contrôle | Avant | Après |
|---|---|---|
| Demi-images figées sur 190 | 44 | 0 |
| Demi-images entre V9 et V56 où le haut du corps est presque arrêté (moins de 0,6 m/s) | 10 | 0 |
| Demi-images où le manche entre dans le corps | 119 | 104 (mesuré avant le dernier réglage de la courbe) |

## Défauts connus

- Les filaments les plus hauts de l'arc du coup 3 sortent encore du cadre (V53-66).
- Le coup 1 est sous son repère de luminosité et son arc se croise juste après le contact.
- Entre les coups 1 et 2, la lame rase la tête du mannequin 2 vers A18,7 (défaut de l'animation d'origine). La courbe de temps évite que cela tombe sur une image.
- Le bas du manche entre dans la jupe et le buste sur une partie des images (A0-9, 22-25, 32-34, 49-65).
- Marche : la pointe de la nouvelle lame passe 3 cm sous le sol aux images 18 à 20.
