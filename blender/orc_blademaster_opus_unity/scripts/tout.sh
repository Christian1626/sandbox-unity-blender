#!/bin/zsh
# Rebuilds every Unity asset from the Blender file, on copies. Independent steps run together.
R=${0:A:h:h}; BL=/Applications/Blender.app/Contents/MacOS/Blender; V=$R/../orc_blademaster_opus_vfx/Maitre_des_Lames_vfx.blend; F=$R/travail/tryndamere.blend
b() { $BL -b --factory-startup $1 --python-exit-code 1 --python $R/scripts/$2.py > $R/travail/$2.log 2>&1; local e=$?; echo "$2 exit $e" | tee -a $R/travail/$2.log; return $e; }
[[ $1 == sol ]] && b $V sol &
b $V locomotion & L=$!; b $V tryndamere || exit 1
b $F fx & b $F prep && wait $L || exit 1
b $R/travail/orc_uv.blend cuire & b $R/travail/orc_uv.blend anim & wait
