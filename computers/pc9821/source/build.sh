#!/bin/bash
# build.sh OUT [-DPART=n] : builds the floppy disk OUT. Needs gcc with 32-bit x86 code (gcc -m32 -c), nasm, python3 with numpy and Pillow
set -e; O=$(realpath -m "${1:-$(dirname "$0")/../PC-9821 Benchmark.hdm}"); shift || true; T=$(mktemp -d); trap 'rm -rf $T' EXIT; cp "$(dirname "$0")"/*.{py,c,asm,ld} $T/; cd $T
if [ -n "$KEEP" ] && [ -f "$KEEP/assets.bin" ]; then cp $KEEP/assets.* .; else python3 gen.py .; [ -z "$KEEP" ] || { mkdir -p $KEEP; cp assets.* $KEEP/; }; fi
nasm -f elf32 start.asm -o start.o
gcc -m32 -march=i486 -O2 -ffreestanding -fno-pic -fno-pie -fno-stack-protector -fcf-protection=none -mno-80387 -fno-asynchronous-unwind-tables -fno-tree-loop-distribute-patterns -Wall -Wno-misleading-indentation -Wno-parentheses "$@" -c game.c -o game.o
ld -m elf_i386 -T game.ld start.o game.o -o game.elf; objcopy -O binary -R .bss game.elf game.bin; python3 pack.py game.bin packed; size game.elf | tail -1
nasm -w-number-overflow -DGAME_END=$((0x100000+$(stat -c %s game.bin))) -DPACKED=0x300000 -DPARTS=$(( ($(stat -c %s packed)+8191)/8192 )) -f bin boot.asm -o boot.bin
python3 - "$O" <<'P'
import sys
d=open("boot.bin","rb").read().ljust(8192,b"\0")+open("packed","rb").read(); assert len(d)<=1261568; open(sys.argv[1],"wb").write(d.ljust(1261568,b"\0"))
P
