#!/bin/bash
# build.sh sp OUT.bin [-DPART=n] : needs clang with lld and llvm-objcopy, python3, Pillow
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h ../fb/fb.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || { python3 gen.py $Y; python3 sound.py; }
C="clang -target armv4t-none-eabi -mcpu=arm920t -marm -mfloat-abi=soft -O2 -std=gnu99 -w -ffreestanding -fno-builtin -fomit-frame-pointer"
$C "$@" -c tile.c -o tile.o; $C -c start.S -o start.o
ld.lld -T sp.ld -Map=map start.o tile.o -o game.elf; llvm-objcopy -O binary game.elf game.raw
python3 pack.py game.raw "$O"
