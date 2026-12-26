#!/bin/bash
# make.sh OUTDIR : builds all three versions from the sources, about 35 minutes on 4 processors. Needs llvm-mos (LLVM_MOS), gcc and g++ for x86-64 (with -m32), python3 with numpy and Pillow, ffmpeg. Works in /tmp/k, which is emptied first
set -e; O=$(realpath -m "$1"); mkdir -p "$O" out; cd "$(dirname "$0")"; rm -rf /tmp/k; mkdir -p /tmp/k
for p in bg pal; do g++ -O3 -march=x86-64-v3 -ffast-math -fopenmp -o $p $p.cpp; done; g++ -O3 -march=x86-64-v3 -ffast-math -o snap snap.cpp; bash dcr/mk.sh dcr/dcr.c dcr/dcr
bash all.sh; bash tiles.sh; for s in f r c b; do bash objs.sh $s; done
python3 spr.py f 16; python3 spr.py r 10; python3 spr.py c 8; python3 spr.py b 10; python3 music.py /tmp/k/music.bin game/music.h
python3 enc.py out; bash game/build.sh "$O/TurboGrafx-16 Benchmark.pce"
bash sgx.sh; DATA=$PWD/outg bash game/build.sh "$O/SuperGrafx Benchmark.sgx" -DSGX
bash cd.sh; bash cd/build.sh "$O"; (cd "$O"; md5sum *)
