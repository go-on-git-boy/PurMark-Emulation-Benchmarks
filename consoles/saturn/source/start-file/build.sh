#!/bin/bash
# build.sh OUT.bin : needs gcc-sh-elf, python3
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; T=$(mktemp -d); Q=sh-elf-
echo 'SECTIONS { . = 0; .text : { *(.head) *(.text*) *(.rodata*) } .bss 0x06002000 (NOLOAD) : { } .b 0x06001000 (NOLOAD) : { *(.bss*) *(COMMON) } /DISCARD/ : { *(.comment) *(.eh_frame*) } }' > $T/l.ld
${Q}gcc -m2 -mb -Os -ffreestanding -fomit-frame-pointer -fno-tree-loop-distribute-patterns -Wall -c boot.c -o $T/c.o; ${Q}as -big boot.s -o $T/s.o; ${Q}ld -T $T/l.ld $T/s.o $T/c.o $(${Q}gcc -m2 -mb -print-libgcc-file-name) -o $T/e.elf 2>/dev/null; ${Q}objcopy -O binary -j .text $T/e.elf $T/b.bin
python3 -c "import sys; b=open(sys.argv[1],'rb').read(); print(len(b),'bytes'); open(sys.argv[2],'wb').write(b.ljust(524288,b'\0'))" $T/b.bin "$O"; rm -r $T
