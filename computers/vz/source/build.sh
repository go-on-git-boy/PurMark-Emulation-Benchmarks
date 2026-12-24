#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../VTech Laser Benchmark.vz}"); shift || true; C=common; [ -d common ] || C=../common
export FONT=1; ALLOC=3000 CODE=0x8080 DATA=0xe000 GEN="128 56 64 34 1" . $C/zbuild.sh
