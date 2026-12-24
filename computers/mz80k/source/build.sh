#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Sharp MZ-80K Benchmark.mzf}"); shift || true; C=common; [ -d common ] || C=../common
ALLOC=3000 CODE=0x1280 DATA=0x6000 GEN="80 48 40 29 1" . $C/zbuild.sh
