#!/bin/bash
# build.sh OUT.bin [check number] [one scene] : needs gcc-arm-none-eabi, its libnewlib and python3
set -e; OUT=$(realpath -m "$1"); cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; B=$(mktemp -d); P=arm-none-eabi-
python3 ../colour.py 110,88,36,2222,POKITTO 1 index $B/g.c ${2:-$(cat check)} $3
${P}gcc -mthumb -mcpu=cortex-m0plus -O2 -DG_FILE="\"$B/g.c\"" -ffreestanding -fno-strict-aliasing -fno-common -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces -nostartfiles -T link.ld main.c -o $B/a.elf -lc -lgcc
${P}objcopy -O binary $B/a.elf $B/a.bin; ${P}size $B/a.elf | tail -1
python3 -c "
import sys,struct; b=bytearray(open(sys.argv[1],'rb').read()); struct.pack_into('<I',b,28,-sum(struct.unpack_from('<7I',b))&0xffffffff); open(sys.argv[2],'wb').write(b)" $B/a.bin "$OUT" # the sum that the chip looks at before it starts a program
