#!/bin/bash
# build.sh [flags] : makes "../Xbox 360 Benchmark.xex".
# Needs gcc-powerpc64-linux-gnu 13.3 with its binutils (Ubuntu 24.04) and python3.
# Flags for measuring: -DPART=0 to 3 repeats one scene without an end. -DSNDSUM writes sums of the music into the emulator's log.
set -e; cd "$(dirname "$0")"; OUT=$(cd ..; pwd)/"Xbox 360 Benchmark.xex"; W=$(mktemp -d); cp *.c *.h *.s *.ld *.py $W/; cd $W; P=powerpc64-linux-gnu-
python3 imports.py > imports.s; python3 chips.py > chips.h
${P}gcc -m32 -mcpu=cell -mno-altivec -mno-mfcrf -fno-optimize-sibling-calls -msdata=none -O2 -ffreestanding -fno-stack-protector -fno-pic -fno-pie -fno-asynchronous-unwind-tables -fno-math-errno -fno-strict-aliasing -w -std=gnu11 "$@" -S main.c -o m0.s
# A function whose first jump goes past a loop looks finished to the emulator, unless it begins with this step.
sed -E 's/^([A-Za-z_][A-Za-z0-9_.]*):$/\1:\n\tmflr 0/' m0.s | python3 -c "import sys,re; t=sys.stdin.read(); fn=set(re.findall(r'\.type\s+(\S+), @function',t)); print(re.sub(r'(?m)^(\S+):\n\tmflr 0$',lambda m: m[0] if m[1] in fn else m[1]+':',t),end='')" > m.s
${P}as -a32 -mcell -maltivec m.s -o m.o; ${P}as -a32 -mcell start.s -o s.o; ${P}as -a32 -mcell imports.s -o i.o
${P}ld -m elf32ppc -z noexecstack -T x360.ld -o a.elf s.o m.o i.o; python3 pack.py a.elf "$OUT"; cd /; rm -rf $W; sha256sum "$OUT"
