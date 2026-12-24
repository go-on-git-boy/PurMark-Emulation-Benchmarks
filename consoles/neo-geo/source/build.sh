#!/bin/bash
# build.sh OUTDIR [-DPART=n] : makes the cartridge and our start files. Needs gcc-m68k-linux-gnu, sdcc, python3, Pillow
set -e; O=$(realpath -m "$1"); shift; mkdir -p "$O"; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; cp *.* $B/; cd $B
[ -n "$KEEP" ] || python3 gen.py neogeo
sed -i "s/define PALP 0,\([0-9]*\)ul.*/&\n#define PALP_AT \1/" assets.h; grep -E "const u(8|16) (tune1|tune2|bassn|period|fmtone)\[" assets.h > tune.h
C="m68k-linux-gnu-gcc -m68000 -mshort -O2 -fno-ivopts -std=gnu99 -w -ffreestanding -fno-builtin -fomit-frame-pointer -fno-pic -no-pie -fno-stack-protector -fno-asynchronous-unwind-tables"
$C "$@" -c tile.c -o tile.o; $C -c start.S -o start.o; $C -c bios.S -o bios.o
m68k-linux-gnu-ld -T neogeo.ld -Map map start.o tile.o -o game.elf; m68k-linux-gnu-objcopy -O binary -j .text -j .data game.elf game.bin; m68k-linux-gnu-nm -n game.elf > sym
m68k-linux-gnu-ld -Ttext 0xC00000 -e go bios.o -o bios.elf; m68k-linux-gnu-objcopy -O binary -j .text bios.elf bios.bin
sdasz80 -o snd0.rel snd0.s; sdcc -mz80 --opt-code-size -c snd.c -o snd.rel; sdcc -mz80 --no-std-crt0 --code-loc 0 --data-loc 0xF800 snd0.rel snd.rel -o snd.ihx; sdobjcopy -I ihex -O binary snd.ihx snd.bin
python3 cart.py "$O"
