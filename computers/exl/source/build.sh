#!/bin/bash
# build.sh [OUT] : needs only python3. Steps of each scene, beats (sixtieths of a second) of a step, check number
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../EXL100 Benchmark.rom}"); C=tiny; [ -d tiny ] || C=../tiny
PYTHONDONTWRITEBYTECODE=1 python3 $C/t7000.py 126,126,158,126 5,5,4,5 631DB82A "$O"
