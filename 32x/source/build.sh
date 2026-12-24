#!/bin/bash
# build.sh OUT.32x [-DPART=n] : needs gcc-sh-elf, gcc-m68k-linux-gnu, sdcc, python3 with numpy and pillow
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; mkdir -p build; P=m68k-linux-gnu-; Q=sh-elf-
if [ -z "$KEEP" ]; then
python3 notes.py > notes.h
sdasz80 -o build/zstart.rel zstart.s; sdcc -mz80 --opt-code-speed -c sound.c -o build/sound.rel; sdcc -mz80 --no-std-crt0 --code-loc 0x40 --data-loc 0x1C00 -o build/z80.ihx build/zstart.rel build/sound.rel; ${P}objcopy -I ihex -O binary build/z80.ihx build/z80.bin
python3 gen.py build & python3 back.py build & wait %1; wait %2
fi
${Q}gcc -m2 -mb -O3 -std=gnu99 -ffreestanding -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv -Ibuild -Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused -Wno-maybe-uninitialized "$@" -c main.c -o build/main.o; ${Q}as -big startsh.s -o build/startsh.o; ${Q}as -big span.s -o build/span.o
${Q}ld -T sh.ld build/startsh.o build/main.o build/span.o $(${Q}gcc -m2 -mb -print-libgcc-file-name) -o build/sh.elf; ${Q}objcopy -O binary build/sh.elf build/shprog.bin; ${Q}size build/sh.elf | tail -1
N=$(( ($(stat -c %s build/shprog.bin)+15)/16*16 ))
${P}gcc -m68000 -Wa,--defsym,SHAT=0x4000,--defsym,SHLEN=$N -c start68.s -o build/start68.o; ${P}gcc -m68000 -O2 -ffreestanding -fno-pic -fomit-frame-pointer -fno-tree-loop-distribute-patterns -Ibuild -c main68.c -o build/main68.o; ${P}ld -T m68.ld build/start68.o build/main68.o -o build/m68.elf 2>/dev/null; ${P}objcopy -O binary -j .text build/m68.elf build/m68.bin
python3 -I - "$O" <<'P'
import sys
r=bytearray(0x400000); rd=lambda n:open("build/"+n,"rb").read()
def put(a,b,most): assert len(b)<=most,(hex(a),len(b),most); r[a:a+len(b)]=b
put(0,rd("m68.bin"),0x4000); put(0x4000,rd("shprog.bin"),0xC000); put(0x10000,rd("back.bin"),0x70000); put(0x80000,rd("sh.bin"),0x380000)
s=sum(r[i]<<8|r[i+1] for i in range(512,len(r),2))&65535; r[0x18E]=s>>8; r[0x18F]=s&255; open(sys.argv[1],"wb").write(r); print(len(r),"bytes, used",hex(0x80000+len(rd("sh.bin"))))
P
