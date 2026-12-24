#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIME] : needs sdcc, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Memotech MTX Benchmark.run}"); shift || true
CODE=0x4200 RAM=0xC000 CLK=4000000 FLAGS="-DPAL" SMALL= SLOWER=1 . $([ -d common ] && echo common || echo ../common)/tbuild.sh
