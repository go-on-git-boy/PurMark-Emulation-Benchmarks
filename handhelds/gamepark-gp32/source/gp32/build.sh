#!/bin/bash
# build.sh OUTDIR [-DPART=n, -DTIME] : needs devkitARM (devkitpro/devkitarm on Docker Hub); starts that container by itself when Docker is there
cd "$(dirname "$0")"; OUT=$(realpath -m "$1"); shift; mkdir -p "$OUT"; if [ -z "$DEVKITARM" ]; then T=out$$; mkdir $T; docker run --rm -v "$(cd ..; pwd)":/src -w /src/gp32 devkitpro/devkitarm bash build.sh $T "$@" && python3 pack.py $T "$OUT"; rm -r $T; exit; fi
set -e; P=$DEVKITARM/bin/arm-none-eabi-; X=; [ -f expect.h ] && X="-include expect.h"; B=$(mktemp -d)
${P}gcc -mcpu=arm920t -marm -O2 -ffreestanding -fno-strict-aliasing -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces $X "$@" -nostartfiles -T link.ld start.s span.s main.c -o $B/a.elf -lc -lgcc
${P}objcopy -O binary $B/a.elf "$OUT/game.bin"; ${P}size $B/a.elf; ${P}gcc -mcpu=arm920t -nostdlib -Ttext 0 boot.s -o $B/b.elf; ${P}objcopy -O binary $B/b.elf "$OUT/boot.bin"
