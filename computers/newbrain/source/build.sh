#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../NewBrain Benchmark.bin}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x1010 DATA=0x4800 OPT=--opt-code-speed . $C/smallz.sh
