#!/bin/bash
# build.sh OUT [-D..] : builds the Xbox 360 Benchmark from the files here into OUT (a .xex).
# Needs gcc-powerpc64-linux-gnu (13.3, Ubuntu 24.04) and python3. Nothing of Microsoft's is used.
# -DPART=0 to 3 repeats one scene without an end, for measuring.
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); shift; S=$PWD; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT; P=powerpc64-linux-gnu-
python3 imports.py > "$W/imports.s"; python3 progs.py > "$W/progs.h"
${P}gcc -m32 -mcpu=cell -mno-altivec -mno-mfcrf -fno-optimize-sibling-calls -msdata=none -O2 -ffp-contract=off -fsigned-char -ffreestanding -fno-stack-protector -fno-pic -fno-pie -fno-asynchronous-unwind-tables -fno-math-errno -fno-strict-aliasing -fwrapv -w -std=gnu11 -I"$W" -I. "$@" -S main.c -o "$W/m0.s"
# A function whose first jump goes past a loop looks finished to the emulator, unless it begins with this step.
sed -E 's/^([A-Za-z_][A-Za-z0-9_.]*):$/\1:\n\tmflr 0/' "$W/m0.s" | python3 -c "import sys,re; t=sys.stdin.read(); fn=set(re.findall(r'\.type\s+(\S+), @function',t)); print(re.sub(r'(?m)^(\S+):\n\tmflr 0$',lambda m: m[0] if m[1] in fn else m[1]+':',t),end='')" > "$W/m.s"
${P}as -a32 -mcell -I"$S" "$W/m.s" -o "$W/m.o"; ${P}as -a32 -mcell start.s -o "$W/s.o"; ${P}as -a32 -mcell "$W/imports.s" -o "$W/i.o"
${P}ld -m elf32ppc -z noexecstack -T x360.ld -o "$W/a.elf" "$W/s.o" "$W/m.o" "$W/i.o"
python3 pack.py "$W/a.elf" "$O" >/dev/null
