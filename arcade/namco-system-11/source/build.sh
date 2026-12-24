#!/bin/bash
# build.sh 11|12 [OUTDIR] [-DPART=n] : needs gcc-mipsel-linux-gnu, gcc-h8300-hms (System 12), python3 with numpy
set -e
cd "$(dirname "$0")"; B=$1; shift; O=${1:-../roms$B}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp ./* "$T"/; cd "$T"; P=mipsel-linux-gnu-; H=h8300-hms-
A="-march=r3000 -mabi=32 -msoft-float -G0 -mno-abicalls -fno-pic"
python3 gen.py | grep -v ' spu\[\]\| spu_at\[\]' > data.h; python3 pack.py $B start.s start.s start.s - > waves.h
${P}gcc -c $A -mfp32 -mno-shared -O2 -fno-strict-aliasing -ffreestanding -fno-builtin -fno-tree-loop-distribute-patterns -fomit-frame-pointer -Wall -Wno-parentheses -Wno-unused-function -Wno-misleading-indentation -DBOARD=$B "$@" game.c -o game.o
for f in start boot; do ${P}gcc -c $A $f.s -o $f.o; done
${P}ld -T link.ld start.o game.o -o game.elf; ${P}size game.elf | tail -1; ${P}objcopy -O binary game.elf game.raw
${P}ld -Ttext=0xbfc00000 -e _start boot.o -o boot.elf; ${P}objcopy -O binary -j .text boot.elf boot.raw
if [ $B = 12 ]; then ${H}as sub12.s -o sub.o; ${H}ld -mh8300h -Ttext=0 -e start sub.o -o sub.x; ${H}objcopy -O binary -j .text sub.x sub.bin; else : > sub.bin; fi
python3 pack.py $B boot.raw game.raw sub.bin "$O"; ls -l "$O"/*.zip; [ -n "$MAP" ] && cp game.elf "$MAP"; cd /; rm -r "$T"
