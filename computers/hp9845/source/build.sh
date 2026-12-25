#!/bin/bash
# build.sh [OUT] : needs only python3. Steps of each scene, sixtieths of a second for a step, check number. The file 9845-ppu-color-enhanced-graphics.bin also gets the empty ones beside it
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../hp9845c/9845-ppu-color-enhanced-graphics.bin}"); mkdir -p "$(dirname "$O")"; C=tiny; [ -d tiny ] || C=../tiny
PYTHONDONTWRITEBYTECODE=1 python3 $C/t9845.py 57,70,42,57 11,9,15,11 B6624CC2 "$O"
