#!/bin/bash
# build_cdi.sh OUT : in the folder that make_cdi.py wrote. Needs gcc-m68k-linux-gnu, python3
set -e; O=$(realpath -m "$1"); mkdir -p "$O"; F="-m68000 -O2 -ffreestanding -fno-builtin -nostdlib -fomit-frame-pointer -fno-toplevel-reorder -fno-delete-null-pointer-checks -w"
m68k-linux-gnu-gcc $F -x assembler -c start_cdi.s -o start.o; m68k-linux-gnu-gcc $F -c console_cdi.c -o main.o
m68k-linux-gnu-ld -z noexecstack -T link_cdi.ld start.o main.o -o t.elf; m68k-linux-gnu-objcopy -O binary t.elf t.bin
python3 -I -c "import sys,pickle; sys.path.insert(0,'.'); import cdi_disc; cdi_disc.build(open('t.bin','rb').read(),pickle.load(open('disc.pkl','rb')),sys.argv[1],'PurMark')" "$O"
ls -l "$O"
