#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Timex Sinclair 2068 Benchmark.dck}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x8090 DATA=0xf580 GEN="256 160 32 96 1"  . $C/zbuild.sh
