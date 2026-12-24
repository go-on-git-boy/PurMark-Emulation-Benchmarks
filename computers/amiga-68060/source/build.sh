#!/bin/bash
# build.sh OUT [-DPART=n] : builds the start disk OUT. Needs gcc-m68k-linux-gnu, python3 with numpy and Pillow
set -e; O=$(realpath -m "${1:-$(dirname "$0")/../Amiga 68060 Benchmark.adf}"); shift || true; T=$(mktemp -d); trap 'rm -rf $T' EXIT; cp "$(dirname "$0")"/*.{py,c,s,ld} $T/; cd $T
if [ -n "$KEEP" ] && [ -f "$KEEP/assets.bin" ]; then cp $KEEP/assets.* .; else python3 gen.py . > /dev/null; [ -z "$KEEP" ] || { mkdir -p $KEEP; cp assets.* $KEEP/; }; fi
G=m68k-linux-gnu-; ${G}gcc -m68020-60 -msoft-float -O2 -ffreestanding -fno-pic -fno-pie -fno-stack-protector -fomit-frame-pointer -fno-asynchronous-unwind-tables -fno-tree-loop-distribute-patterns -Wall -Wno-misleading-indentation -Wno-parentheses "$@" -c game.c -o game.o
${G}gcc -m68020 -c start.s -o start.o; L=$(${G}gcc -m68020 -print-libgcc-file-name)
for b in 0 65536; do ${G}ld -T game.ld --defsym BASE=$b start.o game.o $L -o $b.elf 2>&1 | grep -v "GNU-stack\|NOTE\|RWX" || true; ${G}objcopy -O binary -j .text $b.elf $b.bin; done
python3 disk.py "$O" $((0x$(${G}nm 0.elf | grep " stack_top" | cut -d' ' -f1)))
