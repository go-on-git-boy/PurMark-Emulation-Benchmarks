#!/bin/bash
# build.sh [flags] : makes "../Xbox Benchmark.iso" and the two start files in ../start-files.
# Needs clang, lld, make, bison, flex, python3 and a ready built nxdk (github.com/XboxDev/nxdk) in /nxdk: the place is written into the file, so it has to be this one.
# Flags for measuring: -DPART=0 to 3 repeats one scene without an end, -DNOSND no sound, -DNOGLOW no glow.
set -e; cd "$(dirname "$0")"; export NXDK_DIR=/nxdk PATH=/nxdk/bin:$PATH; T=/nxdk/tools
W=$(mktemp -d); cp -r *.c *.h *.cg *.rc *.pgm Makefile start $W/; OUT=$PWD/..; cd $W
for v in solid flat; do $T/cg/linux/cgc -quiet -profile vp20 -o $v.vp.tmp $v.vs.cg; $T/vp20compiler/vp20compiler $v.vp.tmp > $v.vp.inl; done
for f in solid flat bright blur; do $T/fp20compiler/fp20compiler $f.rc > $f.fp.inl; done
make NXDK_DIR=/nxdk X="$*" >log 2>&1 || { tail -20 log; exit 1; }
python3 -I - <<'P'
# the dates inside the file are set to a fixed day, so that every build gives the same file
import struct
d=bytearray(open('game.iso','rb').read()); day=1766534400
assert d[0x10000:0x10014]==b'MICROSOFT*XBOX*MEDIA'; struct.pack_into('<Q',d,0x1001C,(day+11644473600)*10**7)
x=d.index(b'XBEH'); base,=struct.unpack_from('<I',d,x+0x104); cert,=struct.unpack_from('<I',d,x+0x118)
for at in (x+0x114,x+0x148,x+cert-base+4): struct.pack_into('<I',d,at,day)
open('game.iso','wb').write(d)
P
cp game.iso "$OUT/Xbox Benchmark.iso"; cd start; NXDK_DIR=/nxdk T=$W/t bash mk.sh; mkdir -p "$OUT/start-files"; cp out/* "$OUT/start-files/"; rm -rf $W; cd "$OUT"; sha256sum "Xbox Benchmark.iso" start-files/*
