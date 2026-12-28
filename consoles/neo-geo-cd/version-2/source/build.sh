#!/bin/bash
# build.sh neocd OUT.cue [-DPART=n] : makes OUT.cue and OUT.iso. Needs gcc-m68k-linux-gnu, sdcc, python3, Pillow
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
sed -i "s/define PALP 0,\([0-9]*\)ul.*/&\n#define PALP_AT \1/" assets.h; grep -E "const u(8|16) (tune1|tune2|bassn|period|fmtone)\[" assets.h > tune.h
C="m68k-linux-gnu-gcc -m68000 -mshort -O2 -fno-ivopts -std=gnu99 -w -ffreestanding -fno-builtin -fomit-frame-pointer -fno-pic -no-pie -fno-stack-protector -fno-asynchronous-unwind-tables"
$C "$@" -c tile.c -o tile.o; $C -c start.S -o start.o
m68k-linux-gnu-ld -T neocd.ld -Map map start.o tile.o -o game.elf; m68k-linux-gnu-objcopy -O binary -j .text game.elf game.bin; m68k-linux-gnu-nm -n game.elf > sym
sdasz80 -o snd0.rel snd0.s; sdcc -mz80 --opt-code-size -c snd.c -o snd.rel; sdcc -mz80 --no-std-crt0 --code-loc 0 --data-loc 0xF800 snd0.rel snd.rel -o snd.ihx; sdobjcopy -I ihex -O binary snd.ihx snd.bin
python3 disc.py "$O"
