#!/bin/bash
# build.sh 800|5200 OUT [-DPART=n] [-DTIME] : needs llvm-mos (LLVM_MOS=its folder), python3
set -e; M=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=$(mktemp -d); cp *.* $B/; cd $B
cp names_$M.h names.h; cp m$M.inc machine.inc; python3 gen.py tables.c
"$LLVM_MOS/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -nostartfiles -w ${OPT:--O2 -fno-unroll-loops -Wl,-mllvm,-disable-lsr} "$@" -T a8.ld fast.s game.c tables.c -Wl,-Map=map.txt -o rom.bin
grep -E "__end|^ *[0-9a-f]+ +[0-9a-f]+ .* \.(zp|bss|text)$" map.txt
if [ $M = 5200 ]; then cp rom.bin "$O"; else python3 - "$O" <<'P'
import sys,re
r=open('rom.bin','rb').read(); assert len(r)==32768,len(r); s=r[0x7FFE:0x8000]; n=len(r[:0x7FE8].rstrip(b'\0')); e=0x4000+n-1
assert e<0xBC00; open(sys.argv[1],'wb').write(b'\xff\xff\x00\x40'+bytes([e&255,e>>8])+r[:n]+b'\xe0\x02\xe1\x02'+s)
P
fi; [ -z "$KEEP" ] || cp map.txt rom.bin tables.c $KEEP/; cd /; rm -r $B
