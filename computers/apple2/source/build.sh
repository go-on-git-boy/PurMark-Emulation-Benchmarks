#!/bin/bash
# build.sh [OUT.do] [-DPART=n] : needs cc65, python3 with Pillow
set -e
cd "$(dirname "$0")"; O=${1:-../Apple II Benchmark.do}; shift || true; case "$O" in /*) ;; *) O="$PWD/$O";; esac
T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 gen.py > data.s
cc65 -t none --cpu 6502 -Or --static-locals "$@" game.c -o game.s; for f in game data fast; do ca65 -t none --cpu 6502 $f.s -o $f.o; done
ld65 -C a2.cfg -m map.txt -Ln labels.txt fast.o game.o data.o none.lib -o GAME; grep -A12 "^Segment list" map.txt | tail -9
ca65 -t none --cpu 6502 -D MAIN=0x6000 -D MAIN_END=0xC000 -D LOW=0x0900 -D SECTORS=119 boot.s -o boot.o; ld65 -C boot.cfg -o BOOT boot.o
python3 disk.py "$O" BOOT GAME; ls -l "$O"; [ -n "$MAP" ] && cp map.txt labels.txt "$MAP"; cd /; rm -r "$T"
