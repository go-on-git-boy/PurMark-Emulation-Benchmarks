#!/bin/bash
# build.sh OUT.zip : needs gcc-arm-none-eabi, its libnewlib and python3
set -e; OUT=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; X=; [ -f expect.h ] && X="-include expect.h"; B=$(mktemp -d); P=arm-none-eabi-; export PYTHONDONTWRITEBYTECODE=1; python3 smaf.py > $B/songs.h
${P}gcc -marm -mthumb-interwork -mcpu=arm920t -O2 -ffreestanding -fno-strict-aliasing -fno-common -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces -I$B $X "$@" -nostartfiles -T link.ld main.c -o $B/a.elf -lc -lgcc
${P}strip $B/a.elf; python3 pack.py $B/a.elf "$OUT"
