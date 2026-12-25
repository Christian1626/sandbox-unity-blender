#!/bin/zsh
# b.sh lieux ... | b.sh voir <lot> ... : Blender without a window, only what matters printed
cd ${0:A:h}/..; : ${ORC_DEPOT:?root of the Unity project}; export ORC_DEPOT; B=/Applications/Blender.app/Contents/MacOS/Blender; O=${ORC_IMAGES:-$PWD/travail/images}
if [[ $1 == voir ]]; then lot=$2; shift 2; $B -b travail/$lot.blend --python-exit-code 1 --python scripts/voir.py -- $O "$@" 2>&1 | grep -E "Saved|Error|error|Traceback|File \"" | sed 's/.*Saved: //'; else shift; $B -b --python-exit-code 1 --python scripts/lieux.py -- "$@" 2>&1 | grep -v -E "^Read|^Info|MCP|^Blender|^$|Deprec|render  "; fi
