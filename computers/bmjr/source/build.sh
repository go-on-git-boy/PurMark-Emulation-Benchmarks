#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs CC6303 and the Fuzix-Bintools, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Basic Master Jr Benchmark.mot}"); shift || true; C=common68; [ -d common68 ] || C=../common68
CPU=6800 HIGH=44 BASE=2100 ZP=00; . $C/build68.sh
