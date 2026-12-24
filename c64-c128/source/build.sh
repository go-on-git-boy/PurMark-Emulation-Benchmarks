#!/bin/bash
# build.sh [OUTDIR] [-DPART=n] : both programs. Needs cc65, python3 with Pillow
set -e
cd "$(dirname "$0")"; O=${1:-..}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 gen.py > data.s; ca65 -t none data.s -o data.o
for m in 64 128; do
	d=; [ $m = 128 ] && d="-DC128=1"; b=2049; [ $m = 128 ] && b=7169
	cc65 -t none -Or --static-locals $d "$@" game.c -o game.s; ca65 -t none game.s -o game.o; ca65 -t none ${d/-D/-D } fast.s -o fast.o
	ld65 -C c64.cfg -D BASE=$b -m map$m.txt fast.o game.o data.o none.lib -o "$O/C$m Benchmark.prg"; grep -A12 "^Segment list" map$m.txt | tail -9
done
ls -l "$O"/*.prg; [ -n "$MAP" ] && cp map*.txt "$MAP"; cd /; rm -r "$T"
