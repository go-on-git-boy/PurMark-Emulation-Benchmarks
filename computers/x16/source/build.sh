#!/bin/bash
# build.sh OUT.prg [-DPART=n]
set -e
cd "$(dirname "$0")"; O=${1:-../X16 Benchmark.prg}; shift || true; case "$O" in /*) ;; *) O="$PWD/$O";; esac
T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 gen.py > assets.s 2> gen.txt; tail -1 gen.txt | sed 's/.*packed/pictures and tables, packed:/'
cc65 -t none --cpu 65C02 -Osr --static-locals "$@" game.c -o game.s; for f in game assets fast; do ca65 -t none --cpu 65C02 $f.s -o $f.o; done
ld65 -C x16.cfg -m map.txt game.o assets.o fast.o none.lib -o "$O"; grep -A12 "^Segment list" map.txt | tail -9; ls -l "$O"; cd /; rm -r "$T"
