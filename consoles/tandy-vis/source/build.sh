#!/bin/bash
# build.sh OUT.iso [-dPART=n] : needs Open Watcom 2 (WATCOM=its folder), nasm, python3 with Pillow and numpy. BOOT=vis.zip also makes the start file
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; cp ./* $B/; cd $B
[ -n "$KEEP" ] || python3 gen.py vis
W=${WATCOM:?}/binl64; [ -d $W ] || W=$WATCOM/bin; export INCLUDE=
nasm -f obj start.asm -o start.obj
$W/wcc -q -2 -ms -ox -oe=400 -s -zl -zls -zq -zt32767 -w1 "$@" -dDATA_AT=51 -fo=tile.obj tile.c
$W/wlink option quiet, nodefaultlibs, map=game.map, start=start name game.com format dos com file start.obj, tile.obj
python3 -I mkdisc.py game.com data.bin "$O"; ls -l game.com
[ -z "$BOOT" ] || { nasm -f bin boot.asm -o boot.bin; python3 -I -c "import sys,zipfile; b=open('boot.bin','rb').read(); r=b'\xff'*0xF0000+b; z=zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED); [z.writestr(zipfile.ZipInfo(n),d,zipfile.ZIP_DEFLATED) for n,d in (('p513bk0b.bin',r[:0x80000]),('p513bk1b.bin',r[0x80000:]))]; z.close()" "$BOOT"; }
