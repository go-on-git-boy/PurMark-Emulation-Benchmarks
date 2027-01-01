#!/bin/bash
# pack_hs.sh FOLDER : packs every scene, about twenty minutes on four processors
mkdir -p $1; export OMP_NUM_THREADS=1; for a in "0 4096 ${B0:-2500000} $1/f0 90000 4" "1 4096 ${B1:-1900000} $1/f1 90000 2" "2 4096 ${B2:-2400000} $1/f2 90000 4" "3 4096 ${B3:-3900000} $1/f3 90000 9"; do python3 film_hs.py $a ${P:-5} 440000 > $1/f${a%% *}.txt 2>&1 & done; wait; for k in 4 5; do python3 film_hs.py $k 1024 100000 $1/f$k 90000 1 2 0 > $1/f$k.txt 2>&1; done; tail -qn 1 $1/f?.txt
