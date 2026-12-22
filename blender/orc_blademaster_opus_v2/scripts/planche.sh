# planche.sh dir out cols w h names... : contact sheet
d=$1; o=$2; c=$3; w=$4; h=$5; shift 5; i=(); f=""; n=0; for x in "$@"; do i+=(-i $d/$x.png); f+="[$n:v]scale=$w:$h:force_original_aspect_ratio=decrease,pad=$w:$h:(ow-iw)/2:(oh-ih)/2[s$n];"; n=$((n+1)); done
for ((k=0;k<n;k++)); do f+="[s$k]"; done; f+="xstack=inputs=$n:layout="; for ((k=0;k<n;k++)); do [[ $k -gt 0 ]] && f+="|"; f+="$(( (k%c)*w ))_$(( (k/c)*h ))"; done; ffmpeg -v error -y "${i[@]}" -filter_complex "$f:fill=black" -frames:v 1 $o
