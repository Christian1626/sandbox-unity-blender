/rigging Rigge puis anime le Maître des Lames : marche, course et combo de trois coups.

## Source et sortie

- Source : `orc_blademaster_opus/Maitre_des_Lames.blend`. Ne la modifie jamais.
- Travaille dans un nouveau dossier `orc_blademaster_opus_anim/`, sur une copie du `.blend`.
- Passe par le MCP Blender. Si le Blender ouvert contient une scène non enregistrée, sauvegardes-en une copie avant de charger la tienne.
- Cible : animation rendue dans Blender. Garde un rig exportable plus tard : 4 influences par sommet au maximum, aucune clé d'échelle.

## Skills

1. Phase rig : skill `rigging`, avec `references/humanoid-rig.md` et `references/mechanical-rig.md`.
2. Phase animation : invoque le skill `animation` avant la première clé, avec `references/walk-cycle.md` et `references/combat-animation.md`.

Si tu t'écartes d'une règle d'un skill, dis laquelle et pourquoi. Un écart est déjà accepté : pas de retopologie.



## Rig

- Armature `ARM_Orc`, noms du skill : `root`, `spine_01` à `spine_03`, `neck`, `head`, `L_/R_clavicle`, `L_/R_arm_upper`, `L_/R_arm_lower`, `L_/R_hand`, `L_/R_leg_upper`, `L_/R_leg_lower`, `L_/R_foot`, `L_/R_toe`. Ajoute un os `pelvis`, des os de torsion aux bras et aux cuisses, une mâchoire et deux segments par doigt à gauche.
- Jambes en IK avec cibles de genou. Bras commutables IK/FK. Colonne en FK.
- Pièces dures rigides, sans déformation : épaulière, brassards, genouillères, plaques de jupe, perles, sabre.
- Épaulière : os propre, enfant de la clavicule droite, qui suit en partie le bras et s'écarte quand il se lève.
- Jupe : un os par plaque, poussé par la cuisse pour éviter les traversées.
- Sabre et gland : attachés à `R_hand`.
- Chaînes secondaires pour la queue de cheval, les rubans, les pans d'écharpe, la bannière et le tissu arrière. Mouvement en retard sur le corps, sans simulation de tissu.
- Teste bras levés, accroupi profond, torsion du buste, cou aux extrêmes et mâchoire ouverte. Montre une planche de ces poses et corrige avant d'animer.

## Animations (30 i/s)

Crée d'abord une pose de garde commune : genoux fléchis, buste de trois quarts, sabre bas en arrière. Les trois coups en partent et y reviennent.

1. **`AN_Orc_Walk`**, 32 images, boucle sur place. Contact 0/16, descente 4/20, passage 8/24, montée 12/28. Démarche lourde : bassin qui bascule, épaules en opposition, sabre porté bas sans toucher ni la jambe ni le sol.
2. **`AN_Orc_Run`**, 20 images, boucle sur place. Contact, poussée, suspension, réception. Buste penché, vraie phase où les deux pieds quittent le sol, cheveux et rubans tirés vers l'arrière.
3. **`AN_Orc_Attack_Light_01`**, 24 images. Taille montante en diagonale, de bas droite à haut gauche, avec un pas en avant. Anticipation 0-7, frappe 7-10, prolongement 10-16, retour 16-24.
4. **`AN_Orc_Attack_Light_02`**, 22 images. Tour complet sur l'appui avant et taille horizontale. Anticipation 0-6, frappe 6-10, prolongement 10-14, retour 14-22.
5. **`AN_Orc_Attack_Heavy`**, 40 images. Appui 0-8, saut et sabre armé au-dessus de la tête 8-20, frappe verticale 20-24, impact figé genou fléchi 24-28, retour en garde 28-40.
6. **`AN_Orc_Attack_Combo`** : les trois coups enchaînés. Coupe le retour des coups 1 et 2 à partir de 60 % de leur durée, sans repasser par la garde.

Marche et course : `root` immobile. Coups : déplacement porté par `root`. Le sabre se manie à une main, la gauche sert de contrepoids.

## Méthode

- Pour chaque animation : poses clés en interpolation constante, puis courbes, puis chevauchement des chaînes secondaires, puis finitions.
- Après les poses clés de toutes les animations, montre une planche par animation et arrête-toi pour attendre mon accord.
- Ensuite, à chaque passe, montre une planche d'images régulières de face et de profil, relève les défauts et corrige-les tant qu'ils restent importants.

## Contrôles à mesurer, avec les chiffres

- Boucles : écart de pose entre la première et la dernière image.
- Pieds : glissement et enfoncement pendant l'appui. En marche et en course, le pied posé recule à vitesse constante.
- Sabre : distance constante à la main, aucune traversée du corps ou du sol.
- Jupe, épaulière et cou : traversées ou ouvertures sur toutes les images.
- Poids normalisés, 4 influences au maximum, aucune clé d'échelle.
- Silhouette : une image arrêtée pendant la frappe suffit à lire la direction du coup.

## Livrables

- `orc_blademaster_opus_anim/Maitre_des_Lames_anim.blend`, avec les six actions conservées et placées en pistes NLA.
- `previews/` : une vidéo MP4 par action (walk, run, light_01, light_02, heavy, combo). Marche et course répétées quatre fois.
- `planches/` : poses de test du rig et poses clés de chaque animation.
- Un court rapport : contrôles mesurés, défauts restants, commandes du rig, modèle, effort, durée, tokens d'entrée et de sortie, lectures du cache, coût. Laisse vides les mesures inconnues.
