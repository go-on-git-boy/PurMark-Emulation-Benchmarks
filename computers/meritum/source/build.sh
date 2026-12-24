#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Meritum I Benchmark.cmd}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x5280 DATA=0xc000 GEN="128 45 64 27 1" . $C/zbuild.sh
