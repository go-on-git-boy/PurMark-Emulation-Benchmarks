#!/bin/bash
# build.sh OUTDIR : makes the cartridge. Needs gcc, python3, numpy, scipy, Pillow. Works in a new empty folder, about 2 minutes
set -e; mkdir -p "$1"; OUT=$(cd "$1"; pwd); S=$(cd "$(dirname "$0")"; pwd); W=$(mktemp -d); cp "$S"/* "$W"; cd "$W"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
gcc -w -O3 host.c -o host -lm; gcc -w -O3 enc.c -o enc -lm
# 1. the Dreamcast's scenes, drawn from its own source: 600 pictures and one more, the sparks apart
for p in 0 1 2 3; do ./host $p 4 f$p.raw 0 601 1 s$p.raw & done; GREY=1 ./host 3 4 fg3.raw 0 601 1 /dev/null & # without the light rays for four greys
 ./host 4 4 f4.raw 0 216 8; ./host 6 4 f6.raw 100 101 1; wait
# 2. four greys, words, the small bar
for p in 0 1 2 3 4 6; do python3 grey.py $p & done; wait; python3 page.py bg
# 3. tiles: 113 cells a picture
K=(".8 .05 .003" ".8 .05 .05" ".6 .05 .01" ".8 .05 .01")
for p in 0 1 2 3; do ./enc 0 bg$p.raw 601 g$p 113 ${K[$p]} 0 & done
./enc 0 bg4.raw 27 g4 113 1 .001 .001 0; ./enc 0 bg6.raw 1 g6 113 1 .02 .02 0; wait
# 4. music, program, cartridge. The last word is the check number that the result page shows as SHOULD BE
python3 pack.py "$OUT/Mega Duck Benchmark.bin" 7BCBE930
[ -n "$KEEP" ] && echo $W || rm -r "$W"
