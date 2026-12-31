#!/bin/bash
# draw.sh : makes the drawings (q0 to q3, qt, qr) again. RENDER: the folder consoles/sg1000/source with the drawing tool made
set -e; cd "$(dirname "$0")"; export RENDER=$(realpath "${RENDER:-../../sg1000/source}") OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for k in 0 1 2 3; do SCENE=$k python3 quant.py $k & J="$J $!"; done; for j in $J; do wait $j; done; python3 pages.py
