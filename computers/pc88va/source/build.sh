#!/bin/bash
# build.sh OUTDIR [-dPART=n] : builds the start disk and the start files for emulators. Needs Open Watcom 2 (WATCOM=its folder), nasm, python3 with numpy and Pillow
set -e; O=$(realpath -m "${1:-$(dirname "$0")/..}"); shift || true; mkdir -p "$O"; T=$(mktemp -d); trap 'rm -rf $T' EXIT; cp "$(dirname "$0")"/*.{py,c,asm,inc} $T/; cd $T
if [ -n "$KEEP" ] && [ -f "$KEEP/big.bin" ]; then cp $KEEP/{big.bin,tables.h} .; else python3 gen.py . > /dev/null; [ -z "$KEEP" ] || { mkdir -p $KEEP; cp big.bin tables.h $KEEP/; }; fi; touch big.h
export WATCOM; W=${WATCOM:?}/binl64; nasm -f obj start.asm -o start.obj
$W/wcc -q -1 -ms -ox -s -zl -zls -zc -zq -zt32767 -w1 "$@" -fo=game.obj game.c >&2 || { $W/wcc -1 -ms -ox -s -zl -zls "$@" -fo=game.obj game.c >&2; exit 1; }
$W/wlink option quiet, nodefaultlibs, map=game.map name game.com format dos com file start.obj, game.obj order clname CODE clname DATA clname BSS || true
[ -z "$MAP" ] || cp game.map $MAP
python3 - "$O/PC-88 VA Benchmark.hdm" <<'P'
import sys,subprocess
g=bytes(256)+open("game.com","rb").read(); assert len(g)<63000,len(g); n=-(-len(g)//8192); b=open("big.bin","rb").read(); m=-(-len(b)//8192)
subprocess.check_call(["nasm",f"-DGAME={n}",f"-DPARTS={n+m}","-f","bin","boot.asm","-o","boot.bin"])
d=open("boot.bin","rb").read().ljust(8192,b"\0")+g.ljust(n*8192,b"\0")+b; open(sys.argv[1],"wb").write(d.ljust(1261568,b"\0")); print("program",len(g),"pictures",len(b),"parts",n,m)
P
# the start files MAME wants: our own start ROM, the rest are zeros
nasm -f bin rom.asm -o rom.bin; rm -rf "$O/mame"; python3 mkroms.py rom.bin "$O/mame/pc88va"
