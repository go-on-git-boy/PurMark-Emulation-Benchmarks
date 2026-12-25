#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs z88dk 2.4, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../NEC TK-80 Benchmark.bin}"); shift || true; C=common80; [ -d common80 ] || C=../common80
HIGH=28 EXTRA=quads.asm AFLAGS="-DSCREEN_=0x7E00 -DROWS_=14" . $C/build80.sh
