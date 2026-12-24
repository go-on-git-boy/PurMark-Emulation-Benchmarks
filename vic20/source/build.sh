#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs cc65, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Commodore VIC-20 Benchmark (35k).prg}"); shift || true; C=common; [ -d common ] || C=../common
GEN="160 160 20 96 1" . $C/ccbuild.sh
