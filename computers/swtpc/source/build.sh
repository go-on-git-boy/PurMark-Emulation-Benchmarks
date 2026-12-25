#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs CC6303 and the Fuzix-Bintools, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../SWTPC 6800 Benchmark.s19}"); shift || true; C=common68; [ -d common68 ] || C=../common68
EXTRA="term68.s" CPU=6800 HIGH=48 BASE=0100 ZP=00; . $C/build68.sh
