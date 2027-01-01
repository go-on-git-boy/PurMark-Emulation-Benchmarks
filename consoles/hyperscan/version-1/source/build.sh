#!/bin/bash
# build.sh hs OUT.bin [-DPART=n] : needs gcc 4.9 and binutils for score-elf, python3, Pillow
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h ../fb/fb.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
C="score-elf-gcc -mel -mscore7 -G0 -O2 -std=gnu99 -w -ffreestanding -fno-builtin -fomit-frame-pointer"
$C "$@" -c tile.c -o tile.o; $C -c start.S -o start.o
score-elf-ld -EL -T hs.ld -Map=map start.o tile.o -o game.elf; score-elf-objcopy -O binary -R .bss game.elf HYPER.EXE
score-elf-objdump -d game.elf | python3 fix.py HYPER.EXE
python3 disc.py HYPER.EXE "$O"
