#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIME] : needs sdcc, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Spectravideo Benchmark.rom}"); shift || true
CODE=0x0200 RAM=0xC000 CLK=3579545 FLAGS= SMALL= SLOWER= . $([ -d common ] && echo common || echo ../common)/tbuild.sh
