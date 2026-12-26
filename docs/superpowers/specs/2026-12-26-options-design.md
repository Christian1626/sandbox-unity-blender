# Menu Options et pause

Choix de l'utilisateur, 2026-12-26 : « echap met en pause, et je veux le voile ». Maquette n° 4 sur 5, gardée hors du dépôt dans `unity-blademaster-evolution/2026-12-26_10_maquettes-options`.

## But

Choisir la qualité de l'image et le reste des réglages depuis le jeu, dans un bandeau discret, le jeu restant visible. Échap ne quitte plus le jeu d'un coup.

Hors sujet : manette, traduction, écran titre, test automatique au premier lancement (proposé, pas demandé).

## Approches

| | Pour | Contre |
|---|---|---|
| **Boucle de jeu arrêtée (choisie)** | rien ne bouge, aucun calcul ne voit un temps nul ; déjà fait par `Chargement.Geler` | ce qui se dessine à chaque image (herbe, ramures) doit être redemandé pendant la pause |
| `Time.timeScale = 0` seul | une ligne | `SmoothDamp` et les divisions par `dt` donnent des valeurs invalides : caméra, porte et corbeaux cassés au retour |
| UI Toolkit au lieu d'IMGUI | mise en page toute faite | second système d'interface à côté du premier |

Interface en IMGUI, comme les touches et la barre des sorts. Police du système (Candara, Optima sur Mac), proche de la maquette et sans fichier à ajouter.

## Comportement

- **Échap** ouvre le bandeau et arrête le jeu ; Échap ou « Reprendre » le ferme. Pendant l'éclair du troisième coup, la pause attend la fin de l'éclair.
- Chaque réglage agit tout de suite, sur l'image arrêtée, et se garde d'un lancement à l'autre (`PlayerPrefs`, comme les touches des sorts).
- Une résolution ou un affichage se confirme en 15 secondes, sinon l'ancien revient.
- « Réglages d'origine » et « Quitter » demandent un second clic.
- Souris, ou clavier : flèches, Entrée, Tab.

## Réglages

Préréglages : Faible, Moyen, Élevé, Très élevé. « Personnalisé » s'affiche quand les huit lignes de l'image ne correspondent à aucun. **Très élevé, valeur d'origine, est l'image d'aujourd'hui au pixel près.**

| Image | Faible | Moyen | Élevé | Très élevé |
|---|---|---|---|---|
| Échelle de rendu | 67 % | 77 % | 100 % | 100 % |
| Anticrénelage | non | 2× | 2× | 4× |
| Ombres (carte, portée) | 1024, 16 m | 2048, 20 m | 4096, 22 m | 4096, 24 m |
| Brume (lignes) | 270 | 360 | 450 | 540 |
| Reflets du lac (lignes) | 240 | 360 | 540 | 720 |
| Lumières des sorts (par effet) | 1 | 2 | 4 | toutes |
| Herbe et feuilles | 35 % | 60 % | 80 % | 100 % |
| Détail des monstres (décalage des niveaux) | 0,9 | 0,6 | 0,3 | actuel |

- **Écran** : affichage, résolution, synchro verticale, limite d'images (60, 120, écran, sans ; d'origine : celle de l'écran), luminosité, afficher les FPS (case).
- **Son** : son (touche L), général, musique, coups et sorts, ambiance. D'origine 100 % : le mixage ne change pas. Le son reste coupé à chaque lancement et ce choix n'est jamais gardé (règle du carnet).
- **Confort** : secousses, flashs réduits, ralentis, taille des textes, rappel des touches.
- **Touches** : vitesse de la souris, axe vertical inversé, touches des sorts (écran K existant, pendant la pause).

Écartés par rapport à la maquette : « En arrière-plan » et « Muet en arrière-plan », car le jeu s'arrête déjà quand il perd la fenêtre ; « Muet au lancement », remplacé par la case « Son ».

## Vérifier

1. Pause au milieu d'un combat : positions identiques avant et après, aucune valeur invalide, herbe toujours là.
2. « Très élevé » : même image qu'avant, comparée au pixel dans la même image figée.
3. Chaque préréglage : capture au même cadrage et mesure avec le banc (`Mesure.cs`).
4. Chaque ligne du menu cliquée par de vrais événements de souris, dans un build.
5. Réglages retrouvés au lancement suivant ; son toujours coupé.
