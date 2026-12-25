#!/bin/bash
# build.sh [OUT] : needs only python3. Steps of each scene, clock ticks (27 thousandths of a second) for a step, check number
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Wang 2200 Benchmark.wvd}"); mkdir -p "$(dirname "$O")"; C=tiny; [ -d tiny ] || C=../tiny
PYTHONDONTWRITEBYTECODE=1 python3 $C/t2200.py 48,38,35,55 8,10,11,7 BA769285 "$O"
