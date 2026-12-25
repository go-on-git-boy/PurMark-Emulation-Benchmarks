#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs z88dk 2.4, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Heathkit H89 Benchmark.bin}"); shift || true; C=common80; [ -d common80 ] || C=../common80
HIGH=48 EXTRA="cells.asm queue.asm" AFLAGS="-DIRQ -DVT52 -DROWS_=16 -DSTATUS_=0xED -DREADY_=0x20 -DDATA_=0xE8" . $C/build80.sh
