#!/bin/bash
# build.sh OUT.bin [check number] [one scene] : needs gcc-arm-none-eabi, its libnewlib and python3
set -e; OUT=$(realpath -m "$1"); cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; B=$(mktemp -d); P=arm-none-eabi-
(cd ..; python3 gen.py 144,168,66,2222,PEBBLE $B/g.c ${2:-$(cat pebble/check)} $3)
${P}gcc -mthumb -mcpu=cortex-m3 -O2 -DG_FILE="\"$B/g.c\"" -ffreestanding -fno-strict-aliasing -fno-common -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces -nostartfiles -T link.ld main.c -o $B/a.elf -lc -lgcc
${P}objcopy -O binary $B/a.elf "$OUT"; ${P}size $B/a.elf | tail -1
