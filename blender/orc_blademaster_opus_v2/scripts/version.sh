#!/bin/zsh
# version.sh ancienne|nouvelle|v3 : puts one version of the orc in the Unity project (model, textures, orc shader). The other one stays in its backup.
R=${0:A:h}/../..; A=$R/../unity-blademaster/Assets/Orc; V=$R/orc_blademaster_opus_unity/travail/avant_v2; N=$R/orc_blademaster_opus_v2/travail/nouvelle
L=(Modele/Orc.fbx Textures/T_Orc_{Corps,Tenue,Sabre}_{Couleur,Metal}.png Shaders/Solide.shader)
case $1 in ancienne) S=$V;; nouvelle) S=$N;; v3) S=$N:h/v3;; *) echo "ancienne, nouvelle ou v3"; exit 1;; esac
for f in $L; do [[ -f $S/$f ]] || { echo "manque $S/$f"; exit 1; }; done
for f in $L; do cp $S/$f $A/$f; cmp -s $S/$f $A/$f || { echo "copie KO $f"; exit 1; }; done; echo "version $1 en place"
