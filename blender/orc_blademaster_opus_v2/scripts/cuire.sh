#!/bin/zsh
# Textures (one process per mesh), then the FBX. Arguments: meshes to bake again, all by default; "-" for the FBX alone.
D=${0:A:h}; BL=/Applications/Blender.app/Contents/MacOS/Blender; T=$D/../travail; L=($@); [[ $# == 0 ]] && L=(Cheveux Corps Tenue Sabre); [[ $1 == - ]] && L=(); P=()
for g in $L; do $BL -b --factory-startup $T/orc_v2.blend --python-exit-code 1 --python $D/atlas.py -- $g > $T/atlas_$g.log 2>&1 & P+=($!); sleep 2; done
for p in $P; do wait $p || { echo KO; grep -h -A12 Traceback $T/atlas_*.log; exit 1; }; done; for g in $L; do grep -h "^ATLAS" $T/atlas_$g.log; done
$BL -b --factory-startup $T/orc_v2.blend --python-exit-code 1 --python $D/export.py > $T/export.log 2>&1 || { grep -A12 Traceback $T/export.log; exit 1; }
grep -E "^(FBX|ECART|REPOS)" $T/export.log
