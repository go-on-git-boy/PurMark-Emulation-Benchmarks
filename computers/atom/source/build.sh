#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs cc65, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Acorn Atom Benchmark.atm}"); shift || true; C=common; [ -d common ] || C=../common
export HUDFONT=1; GEN="192 160 24 96 1" . $C/ccbuild.sh
