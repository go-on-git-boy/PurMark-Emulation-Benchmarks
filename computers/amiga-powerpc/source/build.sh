#!/bin/bash
# build.sh OUT [-DPART=n] : builds the program OUT. Needs gcc-powerpc-linux-gnu, python3 with numpy and Pillow
set -e; O=$(realpath -m "${1:-$(dirname "$0")/../Amiga PowerPC Benchmark.elf}"); shift || true; T=$(mktemp -d); trap 'rm -rf $T' EXIT; cp "$(dirname "$0")"/*.{py,c,s,ld} $T/; cd $T
if [ -n "$KEEP" ] && [ -f "$KEEP/assets.bin" ]; then cp $KEEP/assets.* .; else python3 gen.py . > /dev/null; [ -z "$KEEP" ] || { mkdir -p $KEEP; cp assets.* $KEEP/; }; fi
G=powerpc-linux-gnu-; ${G}gcc -mcpu=7450 -msoft-float -mno-altivec -O2 -ffreestanding -fno-pic -fno-pie -fno-stack-protector -fno-asynchronous-unwind-tables -G0 -fno-tree-loop-distribute-patterns -Wall -Wno-misleading-indentation -Wno-parentheses "$@" -c game.c -o game.o
${G}gcc -mcpu=7450 -c start.s -o start.o; ${G}ld -T game.ld -nostdlib start.o game.o $(${G}gcc -msoft-float -print-libgcc-file-name) -o game.elf 2>&1 | grep -v RWX || true; ${G}strip game.elf; cp game.elf "$O"; ls -l "$O"
