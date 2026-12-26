# Savoir-faire : animations

Marche, course, attaques, réactions. Lire d'abord [general.md](general.md).

## Règles demandées par l'utilisateur

| Règle | Vaut pour | Vient de |
|---|---|---|
| Pas de genoux levés devant en course. Partir de vraies foulées, pas de poses inventées. | tous les bipèdes | course de l'orc, 2026-12-22 |
| Le buste vit en course : épaules qui tournent, balancement, inclinaison vers l'avant. Jamais droit et figé. | tous les bipèdes | course de l'orc, 2026-12-22 |
| Une marche assez rapide. Agrandir les pas, pas seulement accélérer la lecture. | personnage joué | marche de l'orc, 1,24 puis 2,11 m/s |
| Regarder les bras de près : un coude ou une épaule tordus se voient tout de suite. | tous les bipèdes | bras droit de la course, signalé deux fois |
| En course, bras droit tendu et lame qui traîne au sol, parce que l'arme est lourde. | orc et sa lame, porteurs d'arme lourde | 2026-12-22 |
| Enchaînement fluide entre les attaques : ralentir à l'impact, ne jamais figer. | tous les combos | combo VFX, 2026-12-22 |
| Reprendre la main vite après un coup : une touche de direction coupe la fin du geste. | personnage joué | 2026-12-22 |
| Un coup reçu ne coupe jamais une attaque du joueur, attaques de base comprises : il tressaille, perd de la vie, et le geste va au bout. | personnage joué | « quand mon personnage se fait toucher, ça annule mes attaques de base », 2026-12-26 |
| Une attaque de base ne doit pas être trop simple. | attaques | combo de trois coups, 2026-12-21 |
| L'orc ne lâche pas son arme pendant un sort, sinon le personnage perd sa dynamique. Exception : un sort dont le but est de lancer la lame, et elle revient toute seule. | tous les sorts | taunt « lame plantée » refusé, 2026-12-23 ; lancer d'épée demandé, 2026-12-24 |
| Une épée frappe avec le tranchant, jamais avec le plat. Vérifier l'orientation de la lame à l'impact, image par image, sur les maquettes aussi. | toutes les armes tranchantes | lame géante de l'orc : « il tape avec le plat et non avec la tranche », 2026-12-24 |
| Un taunt est un cri rapide avec une pulsion, pas une pose. | taunt, cris | sorts, 2026-12-23 |
| Un sort de déplacement est court et s'enchaîne tout de suite avec une attaque. | déplacements rapides | surf sur la lame, 2026-12-23 |
| La Veuve de lune garde toujours son bâton dans le dos : elle incante mains nues. | second héros, tous ses sorts | 2026-12-23 |

## Pièges constatés

- **Bras tordu** : le calcul automatique du coude choisissait une épaule tournée de 100 à 168°. Imposer des limites humaines et la continuité avec la pose d'avant (`pose.py`).
- **Bras tendu en arrière** : tranchant tourné vers l'extérieur. L'autre sens casse le poignet et fait passer le manche dans le torse.
- **Transition course et arrêt** : mélanger articulation par articulation fait passer la lame dans les jambes. Mélanger le bras dans le repère du corps (`Orc.Poser`).
- **Saccades** : arrêts sur image, 30 images/s et haut du corps immobile entre deux coups. Sortir les aperçus à 60 images/s.
- **Aperçu de poses clés** : tenues 133 à 266 ms, elles donnent une impression de lag. Prévenir que ce ne sont pas les courbes finales.
- **Boucles** : recopier la première pose sur la dernière clé. Écart visé : 0.
- **Lisser sans faire glisser les pieds** : exclure pieds, jambes et bassin du lissage.
- **Vitesse du jeu** : la recopier dans `Orc.cs` (`vMarche`, `vCourse`) après chaque nouveau cycle, sinon les pieds patinent.

À mesurer à chaque passe : écart de boucle, glissement et enfoncement des pieds, lame contre corps et sol sur toutes les images, coude et poignet dans les limites humaines (`audit.py`).

## Recettes

### Squelette et combo de l'orc (2026-12-21)
- **Skills** : `rigging`, puis `animation`, avec leurs fiches `humanoid-rig`, `mechanical-rig`, `walk-cycle` et `combat-animation` demandées par le prompt.
- **Prompt réutilisable** : `blender/prompt_rigging_animation.md`.
- **Fabrication** : `../blender/orc_blademaster_opus_anim/scripts/` : `rig.py`, `actions.py` (poses), `curves.py` (courbes), `follow.py` (jupe, cheveux, tissus), `audit.py` (mesures).
- **Méthode** : poses clés, accord, courbes, éléments secondaires, finitions. Trois coups : taille montante, tour complet, saut et écrasement.
- **Ajouté ensuite** : prise à deux mains pendant les frappes (`orc_blademaster_opus_vfx/scripts/deux_mains.py`), rythme continu (`lisse.py`).

### Marche et course de l'orc (validées le 2026-12-22, commit `722ea97` ; buste, commit `8a3d8eb`)
- **Skills** : `animation`.
- **Références** :
  - [captures de mouvement CMU](https://github.com/una-dinosauria/cmu-mocap) : 9 foulées de coureurs moyennées, plus des marches rapides.
  - [AnimSchool](https://blog.animschool.edu/?p=634) et [Game Developer](https://www.gamedeveloper.com/art/animating-the-run-cycle) : poses clés d'une course.
- **Fabrication** : `../blender/orc_blademaster_opus_unity/scripts/locomotion.py` et `foulees_ref.json`, puis `anim.py` (écrit `Orc.fbx`). Aperçu et contrôle en environ 25 s.
- **Mesures** : cuisse de -20° à +42°, bassin qui rebondit de 9 cm, coude à 173°, épaules qui tournent de 47°, course à 4,89 m/s, marche à 2,11 m/s.
- **Refusé** : cuisse levée jusqu'à +88°, marche à 1,24 m/s, buste qui ne tournait que de 14°.
- **Reste** : pas de côté et recul sans animation propre (marche tournée ou jouée à l'envers).

### Écorcé : marche et attaque (validées le 2026-12-22, commit `a6c652b`)
- **Skills** : `animation` consulté.
- **Références** : description de la marche et de l'attaque dans `design_sol.json` (GPT Sol).
- **Fabrication** : `../blender/ecorce_concept/v2/scripts/rig.py` (`marche`, `attaque`), planches avec `planche.py`, mesures avec `controle.py`.
- **Ce qui marche** : dos voûté, une jambe qui traîne. Il arme 0,8 s pendant que son cœur s'emballe : le joueur voit venir le coup.
- **Corrigé en route** : bras qui passait devant le crâne ; saut de 33 mm des lambeaux à la reprise de la boucle.
- **Reste** : pieds qui glissent d'environ 2 cm par pas.

### Coup reçu par l'orc (validé le 2026-12-22, commit `a6c652b`)
- **Choix** : l'orc encaisse et recule d'environ 0,8 m s'il ne frappait pas. S'il frappe, le corps tressaille et l'attaque continue (avant le 2026-12-26, le combo était coupé).
- **Fabrication** : `Orc.Encaisser` et `Orc.Flechir`, par le code, sans clip dédié.
