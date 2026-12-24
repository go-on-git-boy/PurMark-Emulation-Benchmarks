#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs cc65, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Acorn Electron Benchmark.rom}"); shift || true; C=common; [ -d common ] || C=../common
export THIN=1; INRAM="music plat draw6502"; GEN="224 160 28 96 1" . $C/ccbuild.sh
