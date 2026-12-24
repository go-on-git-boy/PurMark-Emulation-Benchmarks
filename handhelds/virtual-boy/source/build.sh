#!/bin/bash
# build.sh vb OUT [-DPART=n] : needs v810-gcc (V810=its path up to "v810-"), python3, Pillow
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
${V810:?}gcc -mv810 -msda=0 -mzda=0 -std=gnu99 -O2 -w -ffreestanding -fno-builtin "$@" -c tile.c -o tile.o
${V810}gcc -mv810 -c start.s -o start.o
${V810}gcc -mv810 -nostdlib -T vb.ld start.o tile.o -lgcc -Wl,-Map=map -o game.elf
${V810}objcopy -O binary --gap-fill 0 game.elf "$O"; ${V810}size game.elf
