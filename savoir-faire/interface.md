# Savoir-faire : interface

Ce qui se dessine par-dessus le jeu : vie, sorts, menu, aide. Lire d'abord [general.md](general.md), où se trouve la règle « interface discrète ».

## Pièges constatés

- **Un éditeur lancé sans fenêtre ne dessine jamais `OnGUI` et ne reçoit aucune touche** : contrôler l'affichage dans une app construite, avec un clavier et une souris virtuels de l'Input System, lancée par `open -g` pour ne pas prendre l'écran.
- **Compter les attentes d'un essai en secondes, pas en images** : à 190 images par seconde, des contrôles justes échouaient.
- **`-mesure` appartient à `Mesure.cs`** : un autre banc qui prend le même argument tourne en même temps que lui et fausse les temps.
- **Un signe clair se perd sur le feu et la lave** : cuire un bord sombre dans l'image, la teinte du jeu ne l'efface pas.
- **Une pause ne met jamais `Time.timeScale` à 0** : l'horloge d'Unity peut alors reculer de quelques nanosecondes puis s'arrêter, et la coroutine qui dessine la pause attend pour toujours. Le jeu reste figé, environ une partie sur trois dans l'essai des cartes. Prendre `Chargement.ARRET` (0,0001). Vaut pour tout menu ou écran qui arrête le jeu (2026-12-28).
- **Rangée de signes qui se recentre** : un signe qui s'efface garde son rang jusqu'au bout, sinon son voisin lui passe dessus (écart de 2,7 au lieu de 46).

## Recettes

### Le fil : vie et recharges (validé le 2026-12-26)
- **Skills** : `brainstorming` ; `unity:ui` et `maquettes-compare` (consultés).
- **Choix** : cinq maquettes jouables sur de vraies captures du jeu. Retenue : « Le fil ». Pas retenues : la lune (globe qui décroît dans un coin), les talismans (papiers qui brûlent), le cercle (anneau de lune au sol), la lame (runes sur le sabre).
- **Fabrication** : `Fil.cs`, en IMGUI comme le reste de l'affichage, sans nouveau paquet. Deux images blanches à bord sombre, teintées par le jeu : `blender/hud/signes.py` les dessine (tracés faits pour le jeu, aucune source extérieure). Tailles pour un écran de 1080 de haut.
- **Vie** (`Orc.cs`) : un coup reçu en retire un dixième, plancher à 4 %, pas de mort. Elle remonte d'un cinquième par seconde après 4 s sans coup ni sort. Le soin en rend un dixième. La Veuve partage celle de l'orc.
- **Couleurs** : trait ivoire, perte en rouge sang ; sous 30 % le trait rougit et bat. Le cyan reste aux monstres.
- **Toujours visibles depuis le 2026-12-28** : les sorts appris et leurs touches. Orange quand c'est prêt, gris froid pendant la recharge, avec le signe qui se remplit par le pied. Au premier essai du lac, l'utilisateur était « un peu perdu » sans eux. Un sort qui vient d'être appris s'éclaire. Verdict attendu sur ce nouvel aspect.
- **À la demande** : Tab maintenu ajoute les noms, comme les 7 premières secondes du jeu et le réglage des touches. Échap met en pause et ouvre les options (recette du menu : [ambiance.md](ambiance.md)), où se trouvent « Quitter » et les FPS. La liste des touches et les FPS pendant le jeu sont deux cases des options, décochées d'origine.
- **Pendant la pause** : aucun `Update` ne tourne, `OptionsVue` appelle `Fil.Suivre` à chaque image. Sans cela, les sorts n'apparaîtraient pas quand on change leurs touches depuis les options.
- **Un nouveau sort** : son signe dans `signes.py`, son rang dans `GUERRIER` ou `SORCIERE` de `Fil.cs`, en plus de `Raccourcis.cs` et `Sorts.cs`. L'image est découpée en dixièmes : changer aussi ce nombre.
- **Coût** : aucun écart mesurable avec l'ancienne barre. 83 fps en combat et 126 à 127 au calme des deux côtés (M4 Pro, 2560x1440, 10 monstres, deux passages chacun).
- **Remis à plus tard** : les branches mortes qui se referment sur l'écran quand la vie baisse, et la mort.

### Cartes de sort et barre de croissance (aspect choisi le 2026-12-28, verdict en jeu attendu)
- **Choix** : « écorce et braises », parmi trois directions dessinées par GPT Sol via Copilot. Pas retenues : la pierre de lune, les talismans. L'image dessinée sert de modèle, jamais de texture.
- **Fabrication** : `blender/hud/cartes.py` rend trois planches d'écorce pendues à leurs racines (bois froid, puis lueur et cœur des fissures à part) ; `gravures.py` dessine signes, titres et niveaux en distance au bord. `HudBraise.shader` grave le signe dans le bois, l'allume et jette sa lumière sur l'écorce. Menu Orc > Acte 1 > « Cartes et barre ». Dessin par `Graphics.DrawTexture` dans `OnGUI`.
- **Sources** : écorce Poly Haven `bark_willow_02` (CC0), lettres Cinzel (OFL, `blender/fonts`), signes faits pour le jeu.
- **Corrigé après essai du jeu (2026-12-29)** : écorce rouge-brun, signes en orange plein et fissures allumées sur les trois cartes, loin de la maquette choisie. Maintenant bois charbon (couleur ramenée vers le gris), braises ambre (`Ambre` dans `HudBraise.shader`), fissures presque éteintes sauf sur la carte visée. Toujours reposer le jeu à côté de la maquette avant de livrer.
- **Corrigé en route** : bois orange éclairé partout, au lieu d'un bois presque noir où seules les entailles brûlent ; fissures en polygones, avant de les tordre et de diviser la distance par sa pente ; signes trop petits.
- **Deux numéros à ne pas confondre** : sous la carte, « En jeu : touche 4 » (le sort) et « Prendre : 1 » (le choix). Avec le seul « 1 », on croyait lire la touche du sort.
- **Regarder l'écran, pas seulement les contrôles** : un commentaire `//` glissé au milieu d'une ligne dense a supprimé le dessin des plaques, et les 28 contrôles passaient. Le banc mesure maintenant la couleur de la plaque du milieu.
- **Un nouveau sort** : son tracé dans `signes.py`, son titre dans `gravures.py` et `Cartes.TITRES`, sa phrase dans `DITS`.
- **Juger vite** : peindre les cartes sur une capture, dans une texture, sans construire l'app. Couleurs identiques dans la vraie app.
