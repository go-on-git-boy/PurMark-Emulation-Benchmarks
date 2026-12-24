#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs sdcc, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Philips P2000T Benchmark.cas}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x65F8 DATA=0xc000 GEN="80 66 40 40 1" . $C/zbuild.sh
