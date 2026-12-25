#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs CC6303 and the Fuzix-Bintools, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Alice 90 Benchmark.k7}"); shift || true; C=common68; [ -d common68 ] || C=../common68
CPU=6803 HIGH=66 BASE=4700 ZP=80; . $C/build68.sh
