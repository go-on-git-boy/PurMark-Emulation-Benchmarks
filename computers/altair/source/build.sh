#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs z88dk 2.4, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Altair 8800 Benchmark.bin}"); shift || true; C=common80; [ -d common80 ] || C=../common80
HIGH=48 EXTRA="cells.asm queue.asm" AFLAGS="-DNOQUEUE -DROWS_=16 -DSTATUS_=0x10 -DREADY_=2 -DDATA_=0x11" . $C/build80.sh
