#!/bin/bash
# draw.sh VPP_CSET_C : makes the drawings again (tN.txt, oN.cells), a few minutes. RENDER: the folder consoles/sg1000/source with the drawing tool made
set -e; C=$(realpath "$1"); cd "$(dirname "$0")"
export RENDER=$(realpath "${RENDER:-../../sg1000/source}")
python3 signs.py "$C"; g++ -O3 -march=native -ffast-math -w opt.cpp -o opt
python3 pics.py & python3 comp.py & wait
python3 targ.py; python3 title.py
L=(122 88 74 92 54 84); M=(150 146 160 166 80 27)
for k in 0 1 2 3 4 5; do ./opt $k o$k ${L[$k]} ${M[$k]} & done; wait
python3 build.py test.bin
