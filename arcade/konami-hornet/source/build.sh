#!/bin/bash
# build.sh [OUTDIR] [-Dswitches] : Ubuntu 24.04 with gcc, g++-powerpc-linux-gnu, gcc-m68k-linux-gnu, python3
export PYTHONDONTWRITEBYTECODE=1
set -e
cd "$(dirname "$0")"; O=${1:-../roms}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 letters.py > font.h; python3 dsp.py dsp.bin dsp.sym; set -- -DTITLE='"HORNET BENCHMARK"' "$@"
gcc -O2 -msse2 -mfpmath=sse -ffp-contract=off -fno-strict-aliasing -w -DHOST "$@" game.c stage.c -o maker -lm; ./maker
P=powerpc-linux-gnu-; F="-mcpu=403 -msoft-float -mbig -O2 -funroll-loops -fno-pic -fno-pie -msdata=none -mno-string -ffreestanding -fno-builtin -fno-exceptions -fno-rtti -fno-threadsafe-statics -fno-stack-protector -fno-strict-aliasing -fno-tree-loop-distribute-patterns -fomit-frame-pointer -fno-asynchronous-unwind-tables -w"
for f in game stage; do ${P}g++ $F "$@" -x c++ -c $f.c -o $f.o; done; ${P}gcc -mcpu=403 -c start.S -o start.o; ${P}ld --no-warn-rwx-segments -T game.ld start.o stage.o game.o -o g.elf; ${P}size g.elf | tail -1
${P}objcopy -O binary -j .boot -j .text g.elf boot.bin; ${P}objcopy -O binary -j .last g.elf last.bin
M=m68k-linux-gnu-; ${M}gcc -m68000 -c start68.s -o s0.o; ${M}gcc -m68000 -O2 -DSOFT=20 -ffreestanding -fno-pic -fomit-frame-pointer -fno-tree-loop-distribute-patterns -c sound.c -o s1.o; ${M}ld --no-warn-rwx-segments -T sound.ld s0.o s1.o -o s.elf; ${M}objcopy -O binary -j .text s.elf s.bin
python3 pack.py boot.bin last.bin s.bin "$O"; [ -n "$MAP" ] && { cp g.elf "$MAP"; cp dsp.sym "$MAP.dsp"; }; cd /; rm -r "$T"
