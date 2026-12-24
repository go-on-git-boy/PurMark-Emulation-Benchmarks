#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Colour Genie Benchmark.cas}"); shift || true; C=common; [ -d common ] || C=../common
export FONT=1; ALLOC=3000 CODE=0x5880 DATA=0xaa40 GEN="160 88 20 53 1" . $C/zbuild.sh
