# Maître des Lames : rig et animations

Fichier : `Maitre_des_Lames_anim.blend` (Blender 5.2, 30 images par seconde). Le modèle d'origine n'a pas été modifié (empreinte SHA-1 identique).

## Contrôles mesurés

Mesures prises sur toutes les images de chaque action.

| | Marche | Course | Coup 1 | Coup 2 | Lourd | Combo |
|---|---|---|---|---|---|---|
| Action | `AN_Orc_Walk` | `AN_Orc_Run` | `AN_Orc_Attack_Light_01` | `AN_Orc_Attack_Light_02` | `AN_Orc_Attack_Heavy` | `AN_Orc_Attack_Combo` |
| Durée (images) | 32 | 20 | 24 | 22 | 40 | 65 |
| Écart de pose première/dernière image | 0 mm | 0 mm | 0 mm | 0 mm | 0 mm | 0 mm |
| Glissement du pied posé, médiane par image | 0,01 mm | 0,21 mm | 0,17 mm | 2,08 mm | 0,01 mm | 0,02 mm |
| Glissement du pied posé, maximum par image | 0,6 mm | 1,4 mm | 9,3 mm | 14,8 mm | 6,2 mm | 15,0 mm |
| Enfoncement du pied | 0,1 mm | 0,1 mm | 0,1 mm | 0,1 mm | 0,1 mm | 0,1 mm |
| Point le plus bas de la lame | 300 mm | 438 mm | 543 mm | 594 mm | 17 mm | 17 mm |
| Images où la lame traverse le corps | 0 | 0 | 0 | 0 | 0 | 0 |
| Images où l'épaulière touche la tête | 0 | 0 | 0 | 0 | 0 | 1 |
| Distance du bord du cou au torse (repos 28,6 mm) | 28,6 à 28,7 | 28,6 à 28,7 | 28,6 à 29,3 | 28,6 à 29,0 | 28,6 à 28,7 | 28,6 à 29,3 |
| Images où la jupe croise nettement le pantalon | 0 | 3 | 0 | 0 | 9 | 12 |

- Distance du sabre à la main : constante (variation 0,000 mm).
- Poids : 239 450 sommets, tous normalisés, 4 influences au maximum.
- Clés d'échelle : aucune.
- Pistes NLA : une par action, pose identique à celle de l'action (écart 0,000 mm), vérifié sur le fichier enregistré et rouvert dans un autre Blender.
- Silhouette : `planches/silhouettes.png`, une image arrêtée par frappe.

« Croise nettement » : plus de 1,6 fois les triangles en contact dans la garde (ou au repos si ce nombre est plus grand).

## Défauts restants

- Jupe : de petits morceaux de pantalon apparaissent entre les plaques latérales ou arrière quand les jambes sont très pliées (Course, Lourd, Combo).
- Combo, image 16 : l'épaulière effleure l'oreille quand le sabre passe au-dessus de la tête.
- Attaques : 6 à 15 mm de glissement sur une image, quand le pied quitte ou touche le sol. Dans le Coup 2, le pied avant pivote sous le corps, d'où la médiane de 2 mm.
- Sauts du Lourd et du Combo : la jambe tendue reste jusqu'à 42 mm en deçà de son contrôle, en l'air seulement.
- Pas de flou de mouvement dans les vidéos : essayé, 67 s par image au lieu d'une, et il effaçait la lame.
- L'export vers un moteur de jeu n'a pas été essayé.

## Commandes du rig

`ARM_Orc`, 89 os dont 80 déforment le maillage.

- `root` : déplacement du personnage. Fixe en marche et en course, il porte l'avancée des attaques.
- `CTRL_L_foot`, `CTRL_R_foot` : pieds (IK). `CTRL_L_knee`, `CTRL_R_knee` : direction des genoux. Sans parent, donc fixes au sol quand `root` avance.
- `CTRL_L_hand`, `CTRL_R_hand`, `CTRL_L_elbow`, `CTRL_R_elbow` : mains et coudes en IK, attachés au haut du torse.
- Choix FK ou IK des bras : propriétés `L_arm_IK` et `R_arm_IK` de l'os `root` (0 = FK, 1 = IK). Les six actions utilisent 0.
- Bassin, colonne, cou, tête, clavicules, doigts, jupe, rubans, cheveux et perles : rotation directe des os.
- NLA : seule la piste Marche est active à l'ouverture. Pour voir une autre action, décocher Marche et cocher la sienne.
- Vitesse à donner au personnage dans un jeu : 1,24 m/s en marche, 3,75 m/s en course.

## Écarts aux règles des skills

- Pas de retopologie avant le rig : le modèle fourni est animé tel quel.
- Pas de vidéo de référence : les poses viennent des tableaux de temps du skill.
- Contrôles des pieds et des genoux sans parent, pour garder les appuis exacts pendant les attaques.
- Une clé linéaire par image sur les pieds, la jupe, les rubans, les cheveux et les perles (et sur `root` en attaque) : appuis exacts et tissu simulé. Le tronc, la tête et les bras gardent peu de clés, en Bézier. Retoucher à la main les parties denses est donc plus long.
- Anticipation du Lourd plus longue que les 4 à 8 images du skill, comme le demande le prompt.

## Mesures de production

| | |
|---|---|
| Modèle | Claude Opus 5.6 |
| Effort | xhigh |
| Durée | 65 min 46 s, attente des réponses de l'utilisateur déduite |
| Tokens d'entrée | 21 634 115, cache compris |
| Dont lectures du cache | 20 944 341 |
| Tokens de sortie | 246 787 |
| Coût estimé | 14,64 $US au tarif public de l'API |

Relevé à l'écriture de ce rapport. Les résumés automatiques du contexte ne sont pas mesurés, donc pas comptés. La création de l'onglet Animations est comprise.
