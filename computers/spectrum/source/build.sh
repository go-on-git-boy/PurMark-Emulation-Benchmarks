#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs sdcc, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../ZX Spectrum Benchmark.tap}"); shift || true; C=common; [ -d common ] || C=../common
ORDER="data notes music plat game draw1z z80" CODE=0x6060 DATA=0xd600 GEN="256 160 32 96 2"  . $C/zbuild.sh
