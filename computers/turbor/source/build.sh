#!/bin/bash
# build.sh [OUT] [-DTIMES] : needs sdcc, python3 with Pillow
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../MSX turbo R Benchmark.rom}"); shift || true; C=$PWD/common; [ -d common ] || C=$(realpath ../common); H=$PWD
GEN="256 180 64 108 8"; T=$(mktemp -d); trap 'rm -rf $T' EXIT; cp $C/*.py $C/*.h $C/game.c $C/music.c $H/*.* "$T"/; cd $T; sed -i 's/^static u16 ch,ck/u16 ch,ck/; s/^static u16 most/u16 most/; s/if (w>most/if (step>1\&\&w>most/' game.c; python3 gen.py $GEN > data.c
python3 - <<'P'
import re
# the pictures go where there is room: A400 to BFFF and C800 to EFFF; spr_off is the address
s=open("data.c").read(); f=lambda n: re.search(r"[^;]*\b"+n+r"\[[^;]*;",s); v=lambda n: [int(x,0) for x in re.findall(r"0x[0-9A-Fa-f]+|\d+",f(n)[0].split("{",1)[1])]
d,o,w,h=v("spr_data"),v("spr_off"),v("spr_w"),v("spr_h"); m=bytearray(0x10000); at={}; free=[[0xA400,0xC000],[0xC800,0xF000]]
for a,n in sorted({a:x*y for a,x,y in zip(o,w,h)}.items(),key=lambda t:-t[1]):
    r=next(r for r in free if r[1]-r[0]>=n); at[a]=r[0]; m[r[0]:r[0]+n]=d[a:a+n]; r[0]+=n
print("room left",[r[1]-r[0] for r in free]); open("spr.bin","wb").write(m)
s=s.replace(f("spr_data")[0],"").replace(f("spr_off")[0],"\nCONST u16 spr_off[]={"+",".join(str(at[a]) for a in o)+"};"); open("data.c","w").write(s)
p=open("plat.c").read(); open("plat.c","w").write(p.replace("{PERIODS}","{"+",".join(str(round(1789772.5/16/92.5/2**(n/12))) for n in range(52))+"}"))
P
M="-mz80 --max-allocs-per-node ${ALLOC:-300} --opt-code-speed --std-sdcc99 -I. --disable-warning 85 --disable-warning 158 --disable-warning 110 --disable-warning 126 --disable-warning 84 --disable-warning 94"
sdasz80 -o start.rel start.s; sdasz80 -o load.rel load.s; sdcc -mz80 --no-std-crt0 load.rel -o l.ihx; for f in game data music plat; do sdcc ${M/speed/$([ $f = game ] && echo speed || echo size)} $([ $f = game ] && echo -DGAME) "$@" -c $f.c -o $f.rel & done; wait
sdcc -mz80 --no-std-crt0 --code-loc 0x4020 --data-loc 0xC200 start.rel game.rel data.rel music.rel plat.rel -o g.ihx
python3 pack.py g.ihx l.ihx "$O"; [ -z "$MAP" ] || cp g.map "$MAP"
