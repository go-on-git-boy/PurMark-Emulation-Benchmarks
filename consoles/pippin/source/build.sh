#!/bin/bash
# build.sh pip OUT.zip [-DPART=n] : needs gcc-powerpc-linux-gnu, python3, Pillow
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h ../fb/fb.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
C="powerpc-linux-gnu-gcc -mcpu=603 -msoft-float -mbig-endian -mno-sdata -G0 -O2 -std=gnu99 -w -ffreestanding -fno-builtin -fno-pic -fno-pie -fomit-frame-pointer -fno-stack-protector -fno-asynchronous-unwind-tables"
$C "$@" -c tile.c -o tile.o; $C -c start.S -o start.o
powerpc-linux-gnu-ld -T pip.ld -Map=map start.o tile.o -o game.elf; powerpc-linux-gnu-objcopy -O binary game.elf game.raw
python3 pack.py game.raw "$O"
