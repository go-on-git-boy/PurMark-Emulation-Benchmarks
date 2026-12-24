#!/bin/bash
# build.sh acan OUT.bin [-DPART=n] : needs gcc-m68k-linux-gnu, python3, Pillow
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
C="m68k-linux-gnu-gcc -m68000 -mshort -O2 -fno-ivopts -std=gnu99 -w -ffreestanding -fno-builtin -fomit-frame-pointer -fno-pic -no-pie -fno-stack-protector -fno-asynchronous-unwind-tables"
$C "$@" -c tile.c -o tile.o; $C -c start.s -o start.o; $C -c boot.s -o boot.o
m68k-linux-gnu-ld -T acan.ld -Map map start.o tile.o -o game.elf; m68k-linux-gnu-objcopy -O binary -j .text game.elf "$O"; python3 -I -c "import sys; p=sys.argv[1]; b=open(p,'rb').read(); n=1<<17
while n<len(b): n*=2
b=bytearray(b+bytes(n-len(b))); b[::2],b[1::2]=b[1::2],b[::2]; open(p,'wb').write(b)" "$O"
[ -z "$BOOT" ] || { m68k-linux-gnu-objcopy -O binary -j .text boot.o boot.bin; python3 -I -c "import sys,zipfile; b=bytearray(open('boot.bin','rb').read()); b[::2],b[1::2]=b[1::2],b[::2]; b=bytes(b); z=zipfile.ZipFile(sys.argv[1],'w'); [z.writestr(zipfile.ZipInfo(n),d) for n,d in (('internal_68k.bin',b+bytes(4096-len(b))),('umc6650.bin',bytes(16)),('internal_6502_1.bin',bytes(8192)),('internal_6502_2.bin',bytes(8192)))]; z.close()" "$BOOT"; }
