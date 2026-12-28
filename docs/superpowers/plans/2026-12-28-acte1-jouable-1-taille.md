# Acte 1 jouable, étape 1 : la taille de l'orc

> Exécution : dans la session principale, tâche par tâche. Les étapes se cochent ici.

**But :** jouer tout l'acte 1 avec un orc de 0,75, 1,1, 1,5 ou 2,18 m, sans que rien d'autre ne change de taille.

**Architecture :** une taille de base, `Orc.Grandeur`, multipliée par le gonflement du Colosse, donne `Orc.Taille` (1 = 2,18 m). Tout ce qui se mesure en mètres autour de l'orc (caméra, vitesses, portées, effets) est multiplié par elle. Les grands sorts gardent leurs calculs à la taille d'origine, dans un repère à part, « l'espace de l'orc », agrandi d'un coup : la taille y est figée au lancement du sort.

**Technique :** Unity 6000.7.1f1, URP 17.7, C#, HLSL.

**Conception :** `docs/superpowers/specs/2026-12-28-acte1-jouable-design.md`

## Contraintes

- À `Grandeur` 1, le jeu est identique à aujourd'hui, au pixel près hors hasard.
- Les monstres et le décor ne changent pas de taille.
- Pas plus lent que `savoir-faire/performances.md`. Jeu muet au lancement.
- Style du projet : identifiants français, commentaires anglais, lignes denses.
- Unity seulement dans une copie hors du dépôt, sans fenêtre. Images dans `unity-blademaster-evolution/2026-12-28_71_acte1-taille`.
- Commits locaux, jamais de push.

## Points à surveiller

1. Changer de taille pendant un sort : le sort garde la sienne, rien ne saute.
2. Loin du départ (290 m) : les effets restent sur l'orc (séquence `loin`).
3. Touche V : la Veuve garde sa taille, l'orc retrouve la sienne.
4. Mur, porte, pont : ni l'orc ni la caméra ne passent au travers à 0,75 m.
5. Brume, herbe, eau et ramures : l'orc se voit à 0,75 m.

## Tâches

### 1. Le corps, la caméra, les pas
Fichiers : `Orc.cs`, `Colosse.cs`, `Arene.cs`, `Traine.cs`, `Traces.cs`, `Sillage.cs`, `Porte.cs`, `Raccourcis.cs`, `Essai.cs`.
Produit : `Orc.HAUT = 2.18f`, `Orc.Grandeur` (écriture), `Orc.Taille` (lecture), `Orc.Allure` (vitesse, `Taille^0.7`), global `_OrcT`.
- [x] Essai `taille` : à 0,75, 1,1, 1,5 et 2,18 m, tête à `Grandeur × 2` m ± 5 %, distance de la caméra à `9 × Grandeur` ± 5 %, glissement des pieds en course au plus celui de la taille 1. Le voir échouer.
- [x] Coder, puis le voir réussir. Touche T : taille suivante.
- [x] Images à la porte, au lac, dans chaque lieu, aux quatre tailles. Commit.

### 2. L'attaque et ses effets
Fichiers : `Orc.cs`, `Effet.cs`, `FX.shader`, `FxCommun.hlsl`, `Sort.shader`, `Crevasse.cs`.
Consomme : `Orc.Taille`, `_OrcT`.
- [x] Essai : à chaque taille, les trois coups touchent un monstre placé à portée de lame et aucun à 1,3 fois cette portée.
- [x] Images des trois coups aux quatre tailles, même cadrage. Commit.

### 3. Le décor qui réagit à l'orc
Fichiers : `Brume.shader`, `Sol.shader`, `Herbe.shader`, `Acte1_Os.shader`, `Solide.shader`, `Ondes.cs`.
- [x] L'orc de 0,75 m se voit au lac, dans l'herbe, la rivière et la brume. Commit.

### 4. Les sorts
Fichiers : `Sorts.cs`, `Rideau.cs`, `Bande.cs`, `Colosse.cs`, `Acier.cs`, `Salve.cs`, `Tornade.cs`, `Lien.cs` et leurs shaders.
- [x] Essai `loin` aux quatre tailles : aucune boîte loin de lui, aucune erreur.
- [x] Chaque sort en images aux quatre tailles, à côté de la taille 1. Un commit par sort.

### 5. Contrôle
- [x] Taille 1 : mêmes images qu'avant sur `combo`, `course`, `tornade`, `salve`, `acier`, `lien`, `colosse`, `cri`.
- [x] Mesure du temps d'image à 0,75 et 1, à 10 et 30 monstres.

  Rendu forcé en 2560x1440 dans l'éditeur, M4 Pro, médiane de 30, trois passages alternés entre l'ancien et le nouveau code :

  | Cas | Avant | Maintenant |
  |---|---|---|
  | 10 monstres | 13,0 à 13,3 ms | 13,3 à 13,4 ms |
  | 30 monstres | 15,6 à 15,8 ms | 15,7 à 15,8 ms |
  | tornade, 10 monstres | 17,9 à 18,4 ms | 17,9 à 18,0 ms |
  | 10 monstres, orc de 0,75 m | | 15,2 à 15,4 ms |
  | 30 monstres, orc de 0,75 m | | 16,3 à 16,6 ms |

  À 0,75 m, 1 à 2 ms de plus : les monstres, plus près de la caméra, couvrent plus d'écran.
- [x] Carnet, images rangées, application Mac essayée. Accepté par l'utilisateur le 2026-12-28.

## À reprendre à l'étape 2

Vu à 0,75 m avec les Écorcés actuels (2,31 m). Rien de tout cela ne vient de la taille de l'orc : ce sont des longueurs écrites pour un monstre de 2,31 m, à lier à la taille du monstre quand les petits Écorcés de 0,9 m arrivent.

- Les monstres cachent l'orc : la caméra est à 3 m de lui, entre eux.
- Âmes des morts (`Poussiere.shader`, `_P_AME`) : grosses taches bleu-vert près de la caméra.
- Portée et zone de touche des monstres (`Ecorce`, `PORTEE` 1,75 et `TOUCHE` 2,15) : ils s'arrêtent juste hors de la petite tornade.
- Lien : places au sol (`PLACES`), rayon du collier (0,40), hauteurs de coupe.
- Vitesse des morceaux d'un monstre tranché.
- Remous de brume d'un monstre (`Brume.shader`, `_Horde`) : ils s'additionnent. Huit monstres au même endroit font une nappe blanche brûlée ; à borner avant de passer à 30 petits.
