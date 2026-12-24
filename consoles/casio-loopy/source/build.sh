#!/bin/bash
# build.sh loopy OUT.bin [-DPART=n] : needs gcc-sh-elf, python3, Pillow. BOOT=file.zip : our own start file too
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
C="sh-elf-gcc -m1 -O2 -std=gnu99 -w -ffreestanding -fno-builtin -fomit-frame-pointer"
$C "$@" -c tile.c -o tile.o; $C -c start.s -o start.o; $C -c boot.s -o boot.o
sh-elf-gcc -m1 -nostdlib -T loopy.ld -Wl,-Map=map start.o tile.o -lgcc -o game.elf; sh-elf-objcopy -O binary -j .text game.elf game.bin
python3 -I - "$O" $BOOT <<'P'
import sys,zipfile
b=open('game.bin','rb').read(); print("cartridge",len(b)); n=1<<19
while n<len(b): n*=2
assert n<=1<<22
def swap(b): b=bytearray(b); b[::2],b[1::2]=b[1::2],b[::2]; return bytes(b)
open(sys.argv[1],'wb').write(swap(b+bytes(n-len(b)))) # the bytes of a word change places, as in every copy of a Loopy cartridge
if len(sys.argv)>2:
    import subprocess; subprocess.run("sh-elf-ld -Ttext=0 -e 0 boot.o -o boot.elf && sh-elf-objcopy -O binary -j .text boot.elf boot.bin",shell=True,check=True); t=open('boot.bin','rb').read()
    z=zipfile.ZipFile(sys.argv[2],'w'); [z.writestr(zipfile.ZipInfo(n),d) for n,d in (('hd6437021.lsi302',t+bytes(32768-len(t))),('hn62434fa.lsi352',bytes(1<<19)))]; z.close()
P
