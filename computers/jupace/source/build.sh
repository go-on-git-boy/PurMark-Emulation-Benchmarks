#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Jupiter Ace Benchmark.ace}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x4140 DATA=0x7600 OPT=--opt-code-speed . $C/smallz.sh
