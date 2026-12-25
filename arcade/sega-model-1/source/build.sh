#!/bin/bash
# build.sh [OUTDIR] [-Dswitches] : Ubuntu 24.04 with gcc, gcc-riscv64-unknown-elf, gcc-m68k-linux-gnu, python3. There is no C compiler for the board's processor (V60), v60.py turns the output of the RISC-V compiler into its code
set -e
cd "$(dirname "$0")"; O=${1:-../roms}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 letters.py > font.h; set -- -DTITLE='"MODEL 1 BENCHMARK"' "$@"
gcc -O2 -msse2 -mfpmath=sse -ffp-contract=off -fno-strict-aliasing -w -DHOST "$@" game.c stage.c -o maker -lm; ./maker
F="-march=rv32im_zicsr_zfinx_zba_zbb -mabi=ilp32 -std=gnu99 -O2 -ffreestanding -fno-math-errno -fno-strict-aliasing -fno-builtin -msmall-data-limit=0 -mno-explicit-relocs -mno-strict-align -fno-asynchronous-unwind-tables -ffp-contract=off -fno-section-anchors -fno-shrink-wrap -fno-jump-tables -fno-tree-loop-distribute-patterns -fsingle-precision-constant -w"
for f in game stage; do riscv64-unknown-elf-gcc $F "$@" -S $f.c -o $f.s; done; python3 v60.py code.bin code.map 0xfc0000 0x500000 stage.s game.s
M=m68k-linux-gnu-; ${M}gcc -m68000 -c start68.s -o s0.o; ${M}gcc -m68000 -O2 -ffreestanding -fno-pic -fomit-frame-pointer -fno-tree-loop-distribute-patterns -c sound.c -o s1.o; ${M}ld --no-warn-rwx-segments -T sound.ld s0.o s1.o -o s.elf; ${M}objcopy -O binary -j .text s.elf s.bin
python3 pack.py code.bin code.map s.bin wave.bin "$O"; [ -n "$MAP" ] && { cp code.map.txt "$MAP"; cp code.map "$MAP.map"; }; cd /; rm -r "$T"
