#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Multi 8 Benchmark.bin}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0xC040 DATA=0xF200 OPT=--opt-code-speed . $C/smallz.sh
