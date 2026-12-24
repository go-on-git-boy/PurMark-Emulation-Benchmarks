#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs sdcc, python3. -DPART=0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../ZX81 Benchmark.p}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x40A0 DATA=0x7B80 STATICS=1 NOIX=1 OPT="--reserve-regs-iy" . $C/smallz.sh
