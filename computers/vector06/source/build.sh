#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs z88dk 2.4, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Vector-06C Benchmark.rom}"); shift || true; C=common80; [ -d common80 ] || C=../common80
HIGH=56 AFLAGS=-DIRQ . $C/build80.sh
