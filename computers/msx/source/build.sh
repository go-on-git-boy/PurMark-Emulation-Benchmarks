#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs sdcc, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../MSX Benchmark.rom}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x4080 DATA=0xd700 GEN="256 160 32 96 1"  . $C/zbuild.sh
