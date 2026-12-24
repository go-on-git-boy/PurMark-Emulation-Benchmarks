#!/bin/bash
# build.sh [-DTIMES] : makes "../Socrates Benchmark.bin" and "../start-file/socrates.zip". Needs sdcc 4.2, python3 with Pillow
set -e; cd "$(dirname "$0")"; H=$PWD; mkdir -p ../start-file; T=$(mktemp -d); cp * "$T"/; cd "$T"
M="-mz80 --max-allocs-per-node ${ALLOC:-3000} --opt-code-speed --std-sdcc99 -I. --disable-warning 85 --disable-warning 158 --disable-warning 110 --disable-warning 126 --disable-warning 84 --disable-warning 94"
[ -n "$MAP" ] && W=-Wl-u
one() { mkdir p$1; cp *.[chs] *.inc *.py p$1; cd p$1; PG=$1 python3 gen.py 160 100 20 60 8 > data.c; for f in start draw; do sdasz80 -l -o $f.rel $f.s; done
	shift; for f in game data music plat; do sdcc $M $X "$@" -c $f.c -o $f.rel; done; sdcc -mz80 --no-std-crt0 --code-loc 0x4400 --data-loc 0xb800 $W start.rel game.rel data.rel music.rel plat.rel draw.rel -o g.ihx; }
for p in 0 1 2 3 4; do (X=-DPAGE=$p; one $p "$@") & J="$J $!"; done; for j in $J; do wait $j; done
sdasz80 -o boot.rel boot.s; sdcc -mz80 --no-std-crt0 boot.rel -o boot.ihx
python3 pack.py "$H/../Socrates Benchmark.bin" "$H/../start-file/socrates.zip" p?/g.ihx boot.ihx; [ -n "$MAP" ] && for p in 0 1 2 3 4; do cp p$p/g.map $MAP$p; cat p$p/*.rst > $MAP$p.rst || true; done; cd /; rm -r "$T"
