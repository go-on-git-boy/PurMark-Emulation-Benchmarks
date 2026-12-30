#!/bin/bash
# pack_loopy.sh FOLDER : packs every scene
mkdir -p $1; export OMP_NUM_THREADS=1; for a in "0 4096 930000 $1/f0 90000 12 4 0 448000" "1 4096 800000 $1/f1 90000 9 4 0 448000" "2 4096 980000 $1/f2 90000 9 4 0 448000" "3 4096 1080000 $1/f3 90000 18 4 0 700000"; do set -- $a; python3 film_loopy.py $a > $4.txt 2>&1 & done; wait; cat $(dirname $4)/f?.txt
for k in 4 5; do python3 film_loopy.py $k 1024 30000 $(dirname $4)/f$k 90000 2 3; done
