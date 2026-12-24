#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs gcc and binutils for pdp11-aout (PDP=where their bin folder is), python3. -DPART=0 to 3 repeats one scene without an end, for measuring
set -e
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../BK-0010 Benchmark.bin}"); shift || true; C=common; [ -d common ] || C=../common; X=${PDP:-$HOME/pdp/inst/bin}/pdp11-aout-
T=$(mktemp -d); cp $C/small.c $C/letters.py *.h *.c *.s *.py $T/; cd $T; python3 letters.py > font.h
for f in small plat; do ${X}gcc -m10 -O2 -ffreestanding -fno-builtin -fcommon -w -I. "$@" -S $f.c -o $f.s; ${X}as -o $f.o $f.s; done; for f in start sums; do ${X}as -o $f.o $f.s; done
${X}ld -N -Ttext 0x200 -e _start -o g.out start.o small.o plat.o sums.o; ${X}objcopy -O binary g.out g.raw; ${X}nm g.out | sort > "${MAP:-/dev/null}"; python3 pack.py g.raw "$O"; grep " __end\| _end" "${MAP:-/dev/null}" || true; cd /; rm -r $T
