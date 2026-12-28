#!/bin/bash
# build_ngpc.sh OUT.ngc [-DPART=n] (MONO=1: for the grey Neo Geo Pocket, build_ngp.sh does that) : needs sdcc (it compiles for a Z80, tlcs_ngpc.py turns that into the Neo Geo Pocket's own instructions) and python3. Runs in the folder that make.py wrote
set -e; O=$1; shift; T=$(mktemp -d)
for f in show lib_ngpc; do sdcc -mz80 --opt-code-speed --max-allocs-per-node ${ALLOCS:-8000} --disable-warning 85 --disable-warning 158 --disable-warning 110 --disable-warning 154 --disable-warning 126 --disable-warning 84 --disable-warning 196 '-DCONSOLE_C="console_ngpc.c"' ${MONO:+-DMONO} "$@" -S $f.c -o $T/$f.asm; done
python3 tlcs_ngpc.py $T/game.bin start_ngpc.s $T/show.asm $T/lib_ngpc.asm
python3 -I - "$O" $T/game.bin ${MONO:+0} <<'P'
import sys,struct
p=open(sys.argv[2],'rb').read(); m=open('music.bin','rb').read(); f=open('film.bin','rb').read()
assert len(p)<=0xFFC0,f'program too long: {len(p)}'; mb=(len(m)+65535)//65536*65536
# the head of a cartridge: 28 bytes of words (some emulators want the maker's name at the end of them; these say how it is), where the program starts, number, colour, name
h=b" NOT MADE BY SNK CORPORATION"+struct.pack("<IHBB",0x200040,0,1,0 if len(sys.argv)>3 else 0x10)+b"PURMARK     "+bytes(16); assert len(h)==64
r=h+p; r+=bytes(65536-len(r))+m+bytes(mb-len(m))+f; n=524288
while n<len(r): n*=2
assert n<=4194304,f'too big: {len(r)}'; open(sys.argv[1],'wb').write(r+bytes(n-len(r))); print('program',len(p),'bytes, film',len(f)//1024,'KB, music',len(m)//1024,'KB, game',n//1024,'KB')
P
[ -n "$KEEPSYM" ] && cp $T/game.bin.sym $T/show.asm "$KEEPSYM"/; rm -r $T
