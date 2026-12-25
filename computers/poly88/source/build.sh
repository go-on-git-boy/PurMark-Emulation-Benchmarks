#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs z88dk 2.4, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Poly-88 Benchmark.img}"); shift || true; C=common80; [ -d common80 ] || C=../common80
HIGH=42 EXTRA=cells.asm AFLAGS="-DASKS -DSCREEN_=0xF800 -DROWS_=14" . $C/build80.sh
