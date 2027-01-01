#!/bin/bash
# build.sh OUT.bin : makes the cartridge (and with BOOT=supracan.zip our own start file); needs gcc-m68k-linux-gnu and python3
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; cd "${G:-.}"; B=$(mktemp -d); trap 'rm -r "$B"' EXIT; [ -n "$BOOT" ] && BOOT=$(realpath -m "$BOOT")
C="m68k-linux-gnu-gcc -m68000 -mshort -O2 -fno-ivopts -std=gnu99 -w -ffreestanding -fno-builtin -fomit-frame-pointer -fno-pic -no-pie -fno-stack-protector -fno-asynchronous-unwind-tables $DEF"
$C -c show.c -o $B/show.o; for f in decode start boot; do m68k-linux-gnu-as -m68000 $f.s -o $B/$f.o; done; cp acan.ld $B/; (cd $B; m68k-linux-gnu-ld -T acan.ld -Map map start.o decode.o show.o -o game.elf; m68k-linux-gnu-objcopy -O binary -j .text game.elf game.bin; m68k-linux-gnu-objcopy -O binary -j .text boot.o boot.bin; m68k-linux-gnu-nm game.elf >sym); [ -n "$KEEP" ] && cp $B/game.elf $B/sym $B/map $KEEP/
python3 -I - "$B" "$O" "$BOOT" <<'P'
import sys,zipfile
B,O,Z=sys.argv[1:4]; s={l.split()[2]:int(l.split()[0],16) for l in open(B+'/sym')}; assert s['K1']-s['K0']==s['K2']-s['K1']==s['K3']-s['K2']==s['K4']-s['K3']==s['K1_draw']-s['K_draw'] and s['K4']<0x8000; print('memory used',hex(s['_ebss']))
def swap(b): b=bytearray(b); b[::2],b[1::2]=b[1::2],b[::2]; return bytes(b)
b=open(B+'/game.bin','rb').read(); n=1<<22; print('cartridge',len(b),'of',n); assert len(b)<=n,'too big'; open(O,'wb').write(swap(b+bytes(n-len(b))))
if Z: b=open(B+'/boot.bin','rb').read(); b=swap(b+bytes(len(b)&1)); z=zipfile.ZipFile(Z,'w'); [z.writestr(zipfile.ZipInfo(n),d) for n,d in (('internal_68k.bin',b+bytes(4096-len(b))),('umc6650.bin',bytes(16)),('internal_6502_1.bin',bytes(8192)),('internal_6502_2.bin',bytes(8192)))]; z.close()
P
