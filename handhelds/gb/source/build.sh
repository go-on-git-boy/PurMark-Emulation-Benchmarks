#!/bin/bash
# build.sh OUTDIR : makes both cartridges. Needs gcc, python3, numpy, scipy, Pillow. Works in a new empty folder, about 2 minutes
set -e; mkdir -p "$1"; OUT=$(cd "$1"; pwd); S=$(cd "$(dirname "$0")"; pwd); W=$(mktemp -d); cp "$S"/* "$W"; cd "$W"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
gcc -w -O3 host.c -o host -lm; gcc -w -O3 enc.c -o enc -lm
# 1. the Dreamcast's scenes, drawn from its own source: 600 pictures and one more, the sparks apart
for p in 0 1 2 3; do ./host $p 4 f$p.raw 0 601 1 s$p.raw & done; GREY=1 ./host 3 4 fg3.raw 0 601 1 /dev/null & # without the light rays for four greys
 ./host 4 4 f4.raw 0 216 8; ./host 6 4 f6.raw 100 101 1; wait
# 2. grey for the Game Boy, words, the small bar
for p in 0 1 2 3 4 6; do python3 grey.py $p & done; wait; python3 page.py 1 bc; python3 page.py 0 bg
# 3. tiles and palettes. Game Boy Color: 144 cells a picture, colours for the handheld's screen; Game Boy: 113 cells
export DOTS=0; K=(".8 .05 .003" ".8 .05 .05" ".6 .05 .01" ".8 .05 .01")
for p in 0 1 2 3; do CORR=1 SAT=1.25 ./enc 1 bc$p.raw 601 c$p 144 1 & ./enc 0 bg$p.raw 601 g$p 113 ${K[$p]} 0 & done
CORR=1 SAT=1.2 ./enc 1 bc4.raw 27 c4 144 1; CORR=1 SAT=1.1 FIXED=1 ./enc 1 bc6.raw 1 c6 144 1; ./enc 0 bg4.raw 27 g4 113 1 .001 .001 0; ./enc 0 bg6.raw 1 g6 113 1 .02 .02 0; wait
# 4. music, program, cartridge. The last word is the check number that the result page shows as SHOULD BE
python3 pack.py 0 "$OUT/Game Boy Benchmark.gb" 7BCBE930; python3 pack.py 1 "$OUT/Game Boy Color Benchmark.gbc" 8B5C3131
[ -n "$KEEP" ] && echo $W || rm -r "$W"
