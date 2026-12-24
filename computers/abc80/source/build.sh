#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../ABC 80 Benchmark.bac}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0xc100 DATA=0xf600 OPT=--opt-code-speed . $C/smallz.sh
