#!/bin/bash
# build.sh OUT.32x [-DPART=n -DPACE0=n ..] : needs gcc-sh-elf, gcc-m68k-linux-gnu, python3 with numpy and Pillow
set -e; O=$(realpath -m "$1"); shift; S=$(cd "$(dirname "$0")" && pwd); B=$(mktemp -d); trap 'rm -rf "$B"' EXIT; cp "$S"/*.* "$B"/; cd "$B"; P=m68k-linux-gnu-; Q=sh-elf-
python3 gen.py > models.log 2>&1 || { tail -20 models.log; exit 1; }
${Q}gcc -m2 -mb -O2 -std=gnu99 -ffreestanding -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv -fno-strict-aliasing -w $CFLAGS "$@" -c main.c -o main.o
${Q}objcopy --rename-section .rodata=.romdata --rename-section .rodata.str1.4=.romdata main.o
${Q}as -big span.s -o span.o; ${Q}as -big startsh.s -o startsh.o; ${Q}as -big data.s -o data.o
${Q}ld -T sh.ld startsh.o main.o span.o data.o $(${Q}gcc -m2 -mb -print-libgcc-file-name) -o sh.elf
${Q}objcopy -O binary -R .romdata sh.elf shprog.bin; ${Q}objcopy -O binary -j .romdata sh.elf rom.bin
N=$(( ($(stat -c %s shprog.bin)+15)/16*16 ))
${P}gcc -m68000 -Wa,--defsym,SHAT=0x4000,--defsym,SHLEN=$N -c start68.s -o start68.o; ${P}gcc -m68000 -O2 -ffreestanding -fno-pic -fomit-frame-pointer -fno-tree-loop-distribute-patterns -c main68.c -o main68.o; ${P}ld -T m68.ld start68.o main68.o -o m68.elf 2>/dev/null; ${P}objcopy -O binary -j .text m68.elf m68.bin
python3 -I - "$O" <<'P'
import sys
r=bytearray(0x400000); rd=lambda n:open(n,"rb").read()
def put(a,b,most): assert len(b)<=most,(hex(a),len(b),most); r[a:a+len(b)]=b
put(0,rd("m68.bin"),0x4000); put(0x4000,rd("shprog.bin"),0x7C000); put(0x80000,rd("rom.bin"),0x380000)
s=sum(r[i]<<8|r[i+1] for i in range(512,len(r),2))&65535; r[0x18E]=s>>8; r[0x18F]=s&255; open(sys.argv[1],"wb").write(r); print(len(r),"bytes, used",hex(0x80000+len(rd("rom.bin"))))
P
[ -z "$ELF" ] || cp sh.elf "$ELF"
