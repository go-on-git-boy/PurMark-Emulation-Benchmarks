#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../VG 5000 Benchmark.bin}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x4C80 DATA=0x7A00 OPT=--opt-code-speed . $C/smallz.sh
