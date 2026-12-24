#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs cc65, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Commodore PET Benchmark.prg}"); shift || true; C=common; [ -d common ] || C=../common
GEN="160 48 20 29 1" . $C/ccbuild.sh
