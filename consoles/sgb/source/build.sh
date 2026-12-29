#!/bin/bash
# build.sh OUT.gb : makes the Super Game Boy cartridge. Needs gcc, python3, numpy, scipy, Pillow. Works in a new empty folder, about 2 minutes on four processor cores. DRAWN=folder keeps the drawn pictures and uses them again
set -e; O=$(realpath -m "$1"); S=$(cd "$(dirname "$0")"; pwd); W=$(mktemp -d); cp "$S"/* "$W"; cd "$W"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
gcc -w -O3 enc.c -o enc -lm
# 1. the Dreamcast's scenes, drawn from its own source: 600 pictures and one more, the sparks apart; the border from its result page
if [ -n "$DRAWN" ] && [ -f "$DRAWN/f6.raw" ]; then ln -s "$DRAWN"/*.raw .; else gcc -w -O3 host.c -o host -lm; gcc -w -O3 -DBORDER host.c -o hostb -lm
 for p in 0 1 2 3; do ./host $p 4 f$p.raw 0 601 1 s$p.raw & done; ./host 4 4 f4.raw 0 216 8; ./hostb 6 4 border.raw 100 101 1; ./host 6 4 f6.raw 100 101 1; wait; [ -z "$DRAWN" ] || { mkdir -p "$DRAWN"; cp *.raw "$DRAWN"; }; fi
# 2. words, the small bar; 3. four palettes and one for each cell in every scene, 94 cells a picture
python3 page.py 1 bs; export DOTS=0 SAT=1.1; L=(.7 .6 .7 .7); R=(3 8 1 3); for p in 0 1 2 3; do LIFT=${L[$p]} ORANGE=${R[$p]} TRIES=24 ./enc 2 bs$p.raw 601 g$p 94 1 & done; ./enc 2 bs4.raw 27 g4 94 1; FIXED=1 ./enc 2 bs6.raw 1 g6 94 1; wait
# 4. border, music, program, cartridge. The last word is the check number that the result page shows as SHOULD BE
python3 border.py; python3 pack.py 0 "$O" ${CHECK:-7BDB324D}; rm -f "$O.sym"
[ -n "$KEEP" ] && echo $W || rm -r "$W"
