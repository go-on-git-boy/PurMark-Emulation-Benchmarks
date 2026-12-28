#!/bin/bash
# build.sh ws|wsc OUT [-dPART=n] : needs Open Watcom 2 (WATCOM=its folder), nasm, python3, Pillow
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
D=; [ $Y = wsc ] && D=-dWSC; W=${WATCOM:?}/binl64; export WATCOM
nasm -f obj start.asm -o start.obj
$W/wcc -q -1 -mc -ox -oe=400 -s -zl -zls -zc -zq -zt32767 -w0 $D "$@" -fo=tile.obj tile.c
$W/wlink option quiet, nodefaultlibs, map=game.map, start=start name game.exe format dos output raw offset=0xF0000 file start.obj, tile.obj order clname DATA segaddr=0 offset=0 noemit clname BSS noemit clname CODE segaddr=0xF000 offset=0
python3 -I - "$O" $Y <<'P'
import sys
p=open('game.exe','rb').read(); assert len(p)<0xFFF0,len(p); d=open('data.bin','rb').read(); n=262144; assert len(d)<=n-65536,len(d)
r=bytearray(d+bytes(n-65536-len(d))+p+bytes(65536-len(p))); r[-16:]=bytes((0xEA,0,0,0,0xF0,0,0,sys.argv[2]=="wsc",1,1,4,0,4,0,0,0)); s=sum(r)&65535; r[-2:]=bytes((s&255,s>>8)); open(sys.argv[1],'wb').write(r); print("program",len(p),"data",len(d))
P
