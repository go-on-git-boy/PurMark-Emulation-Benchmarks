#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Microbee Benchmark.bee}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x0980 DATA=0x6000 GEN="128 87 64 52 1" . $C/zbuild.sh
