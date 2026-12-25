#!/bin/bash
# build.sh [OUT.prg] [64|128] [-DPART=n] : version 2, for the C64 or the C128. Needs cc65, python3 with Pillow
set -e
cd "$(dirname "$0")"; M=${2:-64}; O=$(realpath -m "${1:-../C$M Benchmark.prg}"); shift || true; shift || true; T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 gen.py > data.s; ca65 -t none data.s -o data.o
for m in $M; do
	d=; [ $m = 128 ] && d="-DC128=1"; b=2049; [ $m = 128 ] && b=7169
	cc65 -t none -Or --static-locals $d "$@" game.c -o game.s; ca65 -t none game.s -o game.o; ca65 -t none ${d/-D/-D } fast.s -o fast.o
	ld65 -C c64.cfg -D BASE=$b -m map$m.txt fast.o game.o data.o none.lib -o "$O"; grep -A12 "^Segment list" map$m.txt | tail -9
done
ls -l "$O"; [ -n "$MAP" ] && cp map*.txt "$MAP"; cd /; rm -r "$T"
