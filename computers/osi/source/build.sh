#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs cc65, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Challenger 1P Benchmark.bin}"); shift || true; C=common65; [ -d common65 ] || C=../common65
HIGH=56 . $C/build65.sh
