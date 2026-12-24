#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs z88dk 2.4, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../TRS-80 Model 100 Benchmark.co}"); shift || true; C=common80; [ -d common80 ] || C=../common80
HIGH=56 AFLAGS="-DASKS $AF" . $C/build80.sh
