#!/bin/bash
# build.sh OUT.zip [-DPART=n, -DTIME] : needs gcc-arm-none-eabi, its libnewlib and python3
set -e; OUT=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; X=; [ -f expect.h ] && X="-include expect.h"; B=$(mktemp -d); P=arm-none-eabi-
${P}gcc -marm -mcpu=xscale -O2 -ffreestanding -fno-strict-aliasing -fno-common -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces $X "$@" -nostartfiles -T link.ld start.s main.c -o $B/a.elf -lc -lgcc
${P}objcopy -O binary $B/a.elf $B/a.bin; python3 -c "import sys; w=open(sys.argv[1],'rb').read(4); assert w[1]>>4!=15 and w[3]>>4==10" $B/a.bin; python3 pack.py $B/a.bin "$OUT"
