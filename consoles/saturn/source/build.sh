#!/bin/bash
# build.sh [OUTDIR] [-DPART=n] : needs gcc-sh-elf and python3 with numpy and Pillow
set -e
cd "$(dirname "$0")"; O=${1:-..}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp -r ./* "$T"/; cd "$T"; Q=sh-elf-
python3 gen.py > data.h
F="-m2 -mb -O3 -std=gnu99 -ffreestanding -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv -fno-strict-aliasing"
one() { ${Q}gcc $F -DMUSIC_AT=$1 -Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused-function "${@:2}" -c game.c -o game.o; ${Q}gcc -m2 -mb $(printf "%s\n" "${@:2}" | grep TIME || true) -x assembler-with-cpp -c start.s -o start.o; ${Q}ld -T game.ld start.o game.o $(${Q}gcc -m2 -mb -print-libgcc-file-name) -o game.elf; ${Q}objcopy -O binary game.elf game.raw; }
one 1000 "$@"; at=$(python3 disc.py game.raw data.bin music.wav "$O" "Saturn Benchmark"); one $at "$@" 2>/dev/null; now=$(python3 disc.py game.raw data.bin music.wav "$O" "Saturn Benchmark"); [ $at = $now ] # the game has to know where the music begins
${Q}size game.elf | tail -1; [ -n "$MAP" ] && { cp game.elf "$MAP"; cp who.json "$(dirname "$MAP")"; }; ls -l "$O"/*.bin; cd /; rm -r "$T"
