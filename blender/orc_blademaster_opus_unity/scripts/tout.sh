#!/bin/zsh
# Rebuilds every Unity asset from the Blender file, on copies. Independent steps run together.
R=${0:A:h:h}; BL=/Applications/Blender.app/Contents/MacOS/Blender; F=$R/../orc_blademaster_opus_vfx/Maitre_des_Lames_vfx.blend
b() { $BL -b --factory-startup $1 --python-exit-code 1 --python $R/scripts/$2.py > $R/travail/$2.log 2>&1; echo "$2 exit $?" | tee -a $R/travail/$2.log; }
[[ $1 == sol ]] && b $F sol &
b $F fx & b $F prep || exit 1
b $R/travail/orc_uv.blend cuire & b $R/travail/orc_uv.blend anim & wait
