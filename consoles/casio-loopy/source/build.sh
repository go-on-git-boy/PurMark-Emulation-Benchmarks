#!/bin/bash
# build.sh FOLDER : makes the game, the same game for MAME, and casloopy.zip; needs gcc-sh-elf and python3
set -e; O=$(realpath -m "$1"); mkdir -p "$O/MAME"; cd "$(dirname "$0")"; cd "${G:-.}"; B=$(mktemp -d); trap 'rm -r "$B"' EXIT
C="sh-elf-gcc -m1 -mb -O2 -std=gnu99 -w -ffreestanding -fno-builtin -fomit-frame-pointer -fno-toplevel-reorder $DEF"
$C -S show.c -o $B/show.s; $C -c $B/show.s -o $B/show.o; $C -c start.s -o $B/start.o; $C -c boot.s -o $B/boot.o
sh-elf-gcc -m1 -mb -nostdlib -T loopy.ld -Wl,-Map=$B/map $B/start.o $B/show.o -lgcc -o $B/game.elf; sh-elf-objcopy -O binary $B/game.elf $B/game.bin; sh-elf-size -A $B/game.elf | grep -E "fast|text|bss" >&2; [ -n "$KEEP" ] && cp $B/show.s $B/map $B/game.elf $KEEP/
sh-elf-ld -Ttext=0 -e 0 $B/boot.o -o $B/boot.elf; sh-elf-objcopy -O binary -j .text $B/boot.elf $B/boot.bin
python3 -I - "$B" "$O" <<'P'
import sys,zipfile
B,O=sys.argv[1:3]; b=open(B+'/game.bin','rb').read(); print("cartridge",len(b),"of",1<<22); n=1<<19
while n<len(b): n*=2
assert n<=1<<22,"too big"
def swap(b): b=bytearray(b); b[::2],b[1::2]=b[1::2],b[::2]; return bytes(b)
N='/Casio Loopy Benchmark'; b+=bytes(n-len(b)); open(O+N+'.bin','wb').write(b)
open(O+'/MAME'+N+' (MAME).bin','wb').write(swap(b)) # MAME wants the two bytes of a word the other way round
t=open(B+'/boot.bin','rb').read(); z=zipfile.ZipFile(O+'/MAME/casloopy.zip','w'); [z.writestr(zipfile.ZipInfo(n),d) for n,d in (('hd6437021.lsi302',t+bytes(32768-len(t))),('hn62434fa.lsi352',bytes(1<<19)))]; z.close()
P
