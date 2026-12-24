#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Nascom 2 Benchmark.nas}"); shift || true; C=common; [ -d common ] || C=../common
SKIP=music CODE=0x1080 DATA=0x6000 GEN="96 45 48 27 1" . $C/zbuild.sh
