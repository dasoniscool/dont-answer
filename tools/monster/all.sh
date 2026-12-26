# rebuild everything: bash all.sh [voxel] [texture step: 1 = full, 2 = draft]
cd "$(dirname "$0")"; PY=../../work/venv/Scripts/python; B="/d/Downloads/blender.exe -b --factory-startup -P bake.py --"; $PY creature.py | head -1; $PY parts.py & [ "$1" != 0 ] && { $PY sculpt.py ${1:-.0036}; ($B face 2048; $B body 4096) 2>&1 | grep -E ">>.*saved|Error"; }; wait
$PY skin.py face ${2:-1} & $PY skin.py body ${2:-1} & wait; $PY pack.py | tail -1
