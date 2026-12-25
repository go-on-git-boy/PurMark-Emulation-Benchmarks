#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs CC6303 and the Fuzix-Bintools, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../MC-10 Benchmark.c10}"); shift || true; C=common68; [ -d common68 ] || C=../common68
CPU=6803 HIGH=44 BASE=4700 ZP=80; . $C/build68.sh
