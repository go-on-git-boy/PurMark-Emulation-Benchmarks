#!/bin/bash
# build.sh 800|5200 OUT [-DPART=n] [-DTIME] : needs cc65, python3
set -e; M=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=$(mktemp -d); cp *.* $B/; cd $B
cp names_$M.h names.h; cp m$M.inc machine.inc; python3 gen.py tables.s
cc65 -t none --cpu 6502 -Oirs --static-locals "$@" game.c -o game.s 2>&1 | grep -v Warning: || true; for f in fast game tables head; do ca65 -t none --cpu 6502 $f.s -o $f.o 2>&1 | grep -v Warning: || true; done
ld65 -C a8.cfg -m map.txt fast.o game.o tables.o head.o none.lib -o rom.bin; grep -A9 "^Segment list" map.txt
if [ $M = 5200 ]; then cp rom.bin "$O"; else python3 - "$O" <<'P'
import sys,re
r=open('rom.bin','rb').read(); m=open('map.txt').read(); e=int(re.search(r'RODATA +\w+ +(\w+)',m).group(1),16); s=r[0x7FFE:0x8000]; n=e-0x4000+1
assert e<0xBC00; open(sys.argv[1],'wb').write(b'\xff\xff\x00\x40'+bytes([e&255,e>>8])+r[:n]+b'\xe0\x02\xe1\x02'+s)
P
fi; cd /; rm -r $B
