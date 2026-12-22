#!/bin/zsh
# capturer.sh avant|apres [name prefixes] : import the current files into Unity (edit mode), wait for the shader compiler, capture into captures/<folder>
D=${0:A:h}; O=/Users/christian/.claude/projects/-Users-christian-Documents-repo-unity-blademaster/memory/outils
python3 -I $O/direct.py $D/maj.cs | grep -o 'result":"[^"]*'; for i in {1..60}; do r=$(python3 -I $O/direct.py $D/etat.cs); [[ $r == *compil=False* ]] && break; sleep .5; done; echo $r | grep -o 'result":"[^"]*'
python3 $D/capture.py $D/../captures/$1 $2 | grep -o 'result":"[^"]*'
