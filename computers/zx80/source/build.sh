#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../ZX80 Benchmark.o}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x40C0 DATA=0x7700 OPT=--opt-code-speed . $C/smallz.sh
