#!/bin/bash
# build.sh [OUT] : needs only python3. Steps of each scene, beats (sixtieths of a second) of a step, check number
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../VIP Benchmark.bin}"); C=tiny; [ -d tiny ] || C=../tiny
PYTHONDONTWRITEBYTECODE=1 python3 $C/t1802.py 25,25,33,25 25,25,19,25 00B65944 "$O"
