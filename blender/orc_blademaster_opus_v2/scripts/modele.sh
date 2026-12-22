#!/bin/zsh
# Parts together, then assembly on the skeleton.
D=${0:A:h}; BL=/Applications/Blender.app/Contents/MacOS/Blender; T=$D/../travail; L=($@); [[ $# == 0 ]] && L=(corps bas haut cheveux barbe); P=()
for g in $L; do $BL -b --factory-startup --python-exit-code 1 --python $D/piece.py -- $g > $T/piece_$g.log 2>&1 & P+=($!); done
for p in $P; do wait $p || { echo "piece KO"; grep -h -A12 Traceback $T/piece_*.log; exit 1; }; done; grep -h "^PIECE" $T/piece_*.log
$BL -b --factory-startup $D/../../orc_blademaster_opus_unity/travail/tryndamere.blend --python-exit-code 1 --python $D/modele.py > $T/modele.log 2>&1 || { grep -A12 "Traceback" $T/modele.log; exit 1; }
grep -E "^MODELE|^FAIT|^max inf|^\{" $T/modele.log
