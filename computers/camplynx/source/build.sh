#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Camputers Lynx 96K Benchmark.tap}"); shift || true; C=common; [ -d common ] || C=../common
ALLOC=3000 CODE=0x6880 DATA=0xc000 GEN="256 160 32 96 1" . $C/zbuild.sh
