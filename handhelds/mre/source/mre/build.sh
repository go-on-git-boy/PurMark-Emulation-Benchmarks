#!/bin/bash
# build.sh OUT.vxp [check number] [one scene] : needs gcc-arm-none-eabi and python3
set -e; OUT=$(realpath -m "$1"); cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; B=$(mktemp -d); P=arm-none-eabi-
python3 ../colour.py 120,160,64,2222,"MRE PHONE" 2 rgb565 $B/g.c ${2:-$(cat check)} $3
${P}gcc -mthumb -mthumb-interwork -mcpu=arm920t -O2 -fpic -fvisibility=hidden -DG_FILE="\"$B/g.c\"" -ffreestanding -fno-strict-aliasing -fno-common -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces -S main.c -o $B/a.s; python3 carry.py $B/a.s
${P}gcc -mthumb -mthumb-interwork -mcpu=arm920t -nostdlib -Wl,-pie,--no-dynamic-linker,-z,max-page-size=4096 -T link.ld $B/a.s -o $B/a.elf
${P}size $B/a.elf | tail -1; ${P}strip $B/a.elf; python3 pack.py $B/a.elf "$OUT"
