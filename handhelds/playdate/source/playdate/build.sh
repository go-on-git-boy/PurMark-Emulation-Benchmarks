#!/bin/bash
# build.sh OUT.pdx.zip [-DPART=n, -DTIME] : needs gcc-arm-none-eabi, its libnewlib and python3
set -e; OUT=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; X=; [ -f expect.h ] && X="-include expect.h"; B=$(mktemp -d); P=arm-none-eabi-
${P}gcc -mthumb -mcpu=cortex-m7 -mfloat-abi=hard -mfpu=fpv5-sp-d16 -O2 -mword-relocations -ffreestanding -fno-strict-aliasing -fno-common -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces $X "$@" -nostartfiles -T link.ld -Wl,-q main.c -o $B/a.elf -lc -lgcc
python3 pack.py $B/a.elf "$OUT"
