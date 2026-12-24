#!/bin/bash
# build.sh ngpc|ngp OUT [-DPART=n] : needs sdcc (it compiles for a Z80, tlcs.py turns that into this console's instructions), python3, python3-pil
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
D=; [ $Y = ngpc ] && D=-DCOLOR
sdcc -mz80 --opt-code-speed --max-allocs-per-node ${ALLOCS:-3000} --disable-warning 85 --disable-warning 158 --disable-warning 110 --disable-warning 154 --disable-warning 126 --disable-warning 84 $D "$@" -S tile.c -o tile.asm
python3 tlcs.py game.bin start.s tile.asm
python3 -I - "$O" $Y <<'P'
import sys,struct
p=open('game.bin','rb').read(); d=open('data.bin','rb').read(); c=sys.argv[2]=="ngpc"; n=524288; assert len(d)<=n-65536
# the head of a cartridge: 28 bytes of words (some emulators want to find the maker's name at the end of them; these say how it is), where the program starts, number, colour or not, name
h=b" NOT MADE BY SNK CORPORATION"+struct.pack("<IHBB",0x200040,0,1,0x10 if c else 0)+(b"BENCHMARK C " if c else b"BENCHMARK   ")+bytes(16); assert len(h)==64
b=h+p; b+=bytes(65536-len(b))+d; open(sys.argv[1],'wb').write(b+bytes(n-len(b))); print("data",len(d))
P
