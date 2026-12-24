#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../NEC PC-8001 Benchmark.cmt}"); shift || true; C=common; [ -d common ] || C=../common
ALLOC=3000 CODE=0x8080 DATA=0xd400 GEN="160 96 20 58 1" . $C/zbuild.sh
