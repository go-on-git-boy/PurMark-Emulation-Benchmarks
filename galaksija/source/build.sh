#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs sdcc, python3. -DPART=0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Galaksija Benchmark.gal}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x2A25 STATICS=1 DATA=0x3D40 . $C/smallz.sh
