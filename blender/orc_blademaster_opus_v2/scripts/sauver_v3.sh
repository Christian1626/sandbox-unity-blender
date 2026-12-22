#!/bin/zsh
# sauver_v3.sh : copies the version in the Unity project to travail/v3, where version.sh finds it.
R=${0:A:h}/..; A=$R/../../unity-blademaster/Assets/Orc; V=$R/travail/v3; mkdir -p $V/{Modele,Textures,Shaders,Materiaux}
cp $A/Modele/Orc.fbx{,.meta} $V/Modele/; cp $A/Textures/T_Orc_*.png{,.meta} $V/Textures/; cp $A/Shaders/{Solide.shader,Cheveux.shader,OrcLumiere.hlsl}{,.meta} $V/Shaders/; cp $A/Materiaux/MAT_Orc_*.mat{,.meta} $V/Materiaux/
for f in $V/**/*(.); do cmp -s $f $A/${f#$V/} || { echo "KO $f"; exit 1; }; done; echo "v3 sauvee: $(ls $V/**/*(.) | wc -l) fichiers"
