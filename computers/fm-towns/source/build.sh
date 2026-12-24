#!/bin/bash
# build.sh OUTDIR [-DPART=n] : needs gcc with 32-bit x86 code (gcc -m32 -c), nasm, python3 with numpy and Pillow
set -e
cd "$(dirname "$0")"; O=${1:-..}; shift || true; mkdir -p "$O/geartowns"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp *.py *.c *.asm *.inc *.ld "$T"/; cd "$T"
python3 gen.py . > gen.txt; cat gen.txt | tail -1
CC="gcc -m32 -march=i386 -mtune=i386 -O2 -ffreestanding -fno-pic -fno-pie -fno-stack-protector -fcf-protection=none -mno-80387 -fno-asynchronous-unwind-tables -fno-tree-loop-distribute-patterns -Wall -Wno-misleading-indentation"
# the tune lies behind the program: build once to know how large that is
echo -e '#define TUNE_FROM 0\n#define TUNE_TO 0' > disc.h; nasm -f elf32 start.asm -o start.o; nasm -f elf32 draw.asm -o draw.o
for i in 1 2; do $CC -c "$@" game.c -o game.o; ld -m elf_i386 -T towns.ld start.o draw.o game.o -o game.elf -Map map.txt; objcopy -O binary -R .bss game.elf game.bin; python3 disc.py game.bin tune.pcm > disc.h; done
nasm -w-number-overflow -DSECTORS=$(( ($(stat -c %s game.bin)+2047)/2048 )) -f bin boot.asm -o boot.bin; nasm -f bin rom.asm -o "$O/geartowns/FMT_SYS.ROM"
# the emulator only wants these to be there and as large as the real ones; the game never looks at them
head -c 524288 /dev/zero > "$O/geartowns/FMT_DOS.ROM"; head -c 524288 /dev/zero > "$O/geartowns/FMT_DIC.ROM"; head -c 262144 /dev/zero > "$O/geartowns/FMT_FNT.ROM"
python3 disc.py game.bin boot.bin tune.pcm "$O/FM Towns Benchmark"; size game.elf | tail -1; [ -z "$KEEP" ] || cp game.elf map.txt "$KEEP"/; cd /; rm -r "$T"
