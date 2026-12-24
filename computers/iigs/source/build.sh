#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs cc65, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Apple IIGS Benchmark.po}"); shift || true; C=common; [ -d common ] || C=../common
GEN="256 160 32 96 1" . $C/ccbuild.sh
