#!/bin/bash
# build.sh [OUT.ssd] [-DPART=n]
set -e
cd "$(dirname "$0")"; O=${1:-../BBC Micro Benchmark.ssd}; shift || true; case "$O" in /*) ;; *) O="$PWD/$O";; esac
T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 gen.py > data.s
cc65 -t none --cpu 6502 -Or --static-locals "$@" game.c -o game.s; for f in game data fast; do ca65 -t none --cpu 6502 $f.s -o $f.o; done
ld65 -C bbc.cfg -m map.txt fast.o game.o data.o none.lib -o GAME; grep -A12 "^Segment list" map.txt | tail -9
printf '*RUN GAME\r' > BOOT; python3 ssd.py "$O" "BENCHMARK" '!BOOT=BOOT' 'GAME=GAME:FF2900'; ls -l "$O"; cd /; rm -r "$T"
