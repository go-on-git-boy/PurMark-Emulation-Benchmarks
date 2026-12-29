#!/bin/bash
# build.sh OUT.app [-DPART=n ...] : needs gcc-mipsel-linux-gnu, python3 with numpy and Pillow. GAIN=n: loudness of the music (256 is as recorded)
set -e; O=$(realpath -m "$1"); shift; D=$(cd "$(dirname "$0")"; pwd); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; cp "$D"/*.c "$D"/*.h "$D"/*.py "$D"/start.S "$D"/main.ld "$D"/music.wav "$T"; cd "$T"; mkdir build; python3 gen.py > data.h 2> build/models.log || { tail -5 build/models.log; exit 1; }
X=mipsel-linux-gnu-; F="-EL -march=mips32 -mabi=32 -msoft-float -mno-abicalls -fno-pic -G0"
${X}gcc $F -O3 -std=gnu99 -ffreestanding -fno-builtin -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv -fno-strict-aliasing -Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused -Wno-maybe-uninitialized "$@" -c game.c -o build/main.o; ${X}gcc $F -c start.S -o build/start.o
${X}ld -EL -T main.ld build/start.o build/main.o -o build/game.elf; python3 pack.py build/game.elf "$O"
[ -z "$KEEP" ] || cp data.h build/game.elf "$KEEP"
