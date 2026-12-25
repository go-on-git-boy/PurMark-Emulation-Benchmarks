#!/bin/bash
# build.sh OUT.bin [-DPART=n, -DTIME] : needs gcc-arm-none-eabi, its libnewlib and python3
set -e; OUT=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; X=; [ -f expect.h ] && X="-include expect.h"; B=$(mktemp -d); P=arm-none-eabi-
${P}gcc -marm -mcpu=arm920t -O2 -ffreestanding -fno-strict-aliasing -fno-common -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces $X "$@" -nostartfiles -T link.ld start.s main.c -o $B/a.elf -lc -lgcc
${P}objcopy -O binary $B/a.elf $B/a.bin; python3 pack.py $B/a.bin "$OUT"
