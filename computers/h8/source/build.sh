#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs z88dk 2.4, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Heathkit H8 Benchmark.bin}"); shift || true; C=common80; [ -d common80 ] || C=../common80
HIGH=48 EXTRA="cells.asm queue.asm" AFLAGS="-DIRQ -DVT52 -DROWS_=16 -DSTATUS_=0xFB -DREADY_=1 -DDATA_=0xFA" . $C/build80.sh
