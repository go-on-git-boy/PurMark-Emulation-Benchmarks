#!/bin/bash
# build.sh OUT.mpn [check number] [one scene] : needs gcc-riscv64-unknown-elf and python3
set -e; OUT=$(realpath -m "$1"); cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; B=$(mktemp -d); P=riscv64-unknown-elf-
python3 ../colour.py 160,120,46,2222,"MOPHUN" 4 rgb332 $B/g.c ${2:-$(cat check)} $3
${P}gcc -march=rv32i_zmmul -mabi=ilp32 -mcmodel=medlow -O2 -DG_FILE="\"$B/g.c\"" -ffreestanding -fno-builtin -fno-jump-tables -fno-tree-loop-distribute-patterns -msmall-data-limit=0 -fno-strict-aliasing -fno-common -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces -Wno-attributes -nostdlib -T link.ld main.c -o $B/a.elf
python3 rv2pip.py $B/a.elf "$OUT" $STAT
