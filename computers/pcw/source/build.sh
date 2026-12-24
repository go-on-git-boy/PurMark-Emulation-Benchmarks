#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Amstrad PCW Benchmark.dsk}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x0180 DATA=0x7800 GEN="256 160 32 96 1"  . $C/zbuild.sh
