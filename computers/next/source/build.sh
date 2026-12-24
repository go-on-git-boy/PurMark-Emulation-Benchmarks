#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3 with Pillow
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Spectrum Next Benchmark.nex}"); shift || true; C=$PWD/common; [ -d common ] || C=$(realpath ../common); H=$PWD
GEN="256 180 64 108 8"; T=$(mktemp -d); trap 'rm -rf $T' EXIT; cp $C/*.py $C/*.h $C/game.c $C/music.c $H/*.* "$T"/; cd $T; sed -i 's/^static u16 ch,ck/u16 ch,ck/; s/^static u16 most/u16 most/' game.c; python3 gen.py $GEN > data.c
python3 - <<'P'
s=open("data.c").read(); i=s.index("CONST u8 spr_data["); j=s.index("};",i)+2
open("spr.c","w").write("#include \"plat.h\"\n#pragma constseg SPR\n"+s[i:j]+"\n"); open("data.c","w").write(s[:i]+s[j:])
p=open("plat.c").read(); open("plat.c","w").write(p.replace("{PERIODS}","{"+",".join(str(round(1750000/16/92.5/2**(n/12))) for n in range(52))+"}"))
P
M="-mz80 --max-allocs-per-node 2000 --opt-code-speed --std-sdcc99 -I. --disable-warning 85 --disable-warning 158 --disable-warning 110 --disable-warning 126 --disable-warning 84 --disable-warning 94"
sdasz80 -o start.rel start.s; for f in game data spr music plat; do sdcc $M $([ $f = game ] && echo -DGAME) "$@" -c $f.c -o $f.rel & done; wait
sdcc -mz80 --no-std-crt0 --code-loc 0x4100 --data-loc 0xE000 -Wl-b_SPR=0x0010 start.rel game.rel data.rel spr.rel music.rel plat.rel -o g.ihx
python3 pack.py g.ihx "$O"; [ -z "$MAP" ] || cp g.map "$MAP"
