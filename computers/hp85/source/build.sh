#!/bin/bash
# build.sh [OUT] : needs only python3. Steps of each scene, thousandths of a second for a step, check number. A file with the name hp85bench.bin also gets the list for MAME
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../hp85_rom/hp85bench/hp85bench.bin}"); mkdir -p "$(dirname "$O")"; C=tiny; [ -d tiny ] || C=../tiny
PYTHONDONTWRITEBYTECODE=1 python3 $C/tcapri.py 32,33,27,32 330,320,390,330 8F5FFA80 "$O"; [ "$(basename "$O")" != hp85bench.bin ] || python3 $C/hplist.py "$O"
