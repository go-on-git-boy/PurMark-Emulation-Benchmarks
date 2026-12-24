#!/bin/bash
# build.sh seattle|vegas|viper [OUTDIR] [-Dswitches]
set -e
cd "$(dirname "$0")"; K=$1; shift; O=${1:-../out}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp ./* "$T"/; cd "$T"
W="-O2 -ffreestanding -fno-builtin -fno-math-errno -fno-tree-loop-distribute-patterns -fomit-frame-pointer -fno-strict-aliasing -w"
python3 letters.py > font.h
case $K in seattle) set -- -DTITLE='"SEATTLE BENCHMARK"' "$@"; P=mipsel-linux-gnu-; F="-march=r5000 -mabi=32 -mfp32 -mhard-float -mno-abicalls -fno-pic -G0 -mno-shared -mno-check-zero-division"; L=mips.ld; S=start_mips.S; B=midway;;
vegas) set -- -DTITLE='"VEGAS BENCHMARK"' -DEXPECT=0x783D72A1u -DSHIPS=170 -DCARS=36 -DFOLK=50 -DROBOTS=60 "$@"; P=mipsel-linux-gnu-; F="-march=r5000 -mabi=32 -mfp32 -mhard-float -mno-abicalls -fno-pic -G0 -mno-shared -mno-check-zero-division"; L=mips.ld; S=start_mips.S; B=midway;;
viper) set -- -DTITLE='"VIPER BENCHMARK"' -DEXPECT=0xB57483CCu -DSHIPS=170 -DCARS=36 -DFOLK=44 -DROBOTS=40 "$@"; P=powerpc-linux-gnu-; F="-mcpu=603e -mbig -mno-altivec -msdata=none -fno-pic -ffp-contract=off -fno-stack-protector -mno-string"; L=ppc.ld; S=start_ppc.S; B=viper; X=viper_sound;; esac
for f in game $B; do ${P}gcc $F $W -DBOARD_$K "$@" -c $f.c -o $f.o; done; ${P}gcc $F -DBOARD_$K -c $S -o start.o; [ -n "$X" ] && ${P}gcc $F $W -msoft-float -c $X.c -o $X.o
${P}ld -T $L start.o $B.o ${X:+$X.o} game.o -o g.elf; ${P}size g.elf | tail -1; ${P}objcopy -O binary g.elf g.bin; [ -n "$MAP" ] && cp g.elf "$MAP"
python3 pack.py $K g.bin "$O"; cd /; rm -r "$T"
