#!/bin/bash
# build.sh OUT.bin [check number] [one scene] : needs gcc-arm-none-eabi, its libnewlib and python3
set -e; OUT=$(realpath -m "$1"); cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; B=$(mktemp -d); P=arm-none-eabi-
(cd ..; python3 gen.py 160,128,48,${PACE:-2222},IPOD $B/g.c ${2:-$(cat ipod/check)} $3)
${P}gcc -marm -mcpu=arm7tdmi -O2 -DG_FILE="\"$B/g.c\"" -ffreestanding -fno-strict-aliasing -fno-common -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces -nostartfiles -T link.ld start.s main.c -o $B/a.elf -lc -lgcc
${P}objcopy -O binary $B/a.elf $B/a.bin; python3 pack.py $B/a.bin "$OUT"
