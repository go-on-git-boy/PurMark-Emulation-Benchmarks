#!/bin/bash
# build.sh OUT.zip [-DPART=n, -DTIME] : needs gcc-arm-none-eabi, its libnewlib and python3
set -e; OUT=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; X=; [ -f expect.h ] && X="-include expect.h"; B=$(mktemp -d); P=arm-none-eabi-; python3 smaf.py > $B/songs.h
${P}gcc -marm -mcpu=arm920t -O2 -fpic -ffreestanding -fno-strict-aliasing -fno-common -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces -I$B $X "$@" -nostartfiles -T link.ld -Wl,-q start.s main.c -o $B/a.elf -lc -lgcc
G=($(${P}readelf -SW $B/a.elf | sed 's/\[ *[0-9]*\]//' | awk '$1==".data"{print $3}'))
python3 pack.py $B/a.elf "$OUT" ${G[0]} $(${P}nm $B/a.elf | awk '$3=="got_end"{print $1}')
