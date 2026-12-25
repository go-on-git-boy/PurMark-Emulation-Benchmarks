#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../OSBENCH.COM}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x4080 DATA=0x7800 OPT=--opt-code-speed . $C/smallz.sh
