#!/bin/bash
# build.sh OUT.mmi : the disc (film.py; NOFILM=1 leaves it out), and the start file with the program as $BOOT (pac-n10.bin). Needs llvm-mos (LLVM_MOS=its folder), python3 with numpy, scipy and Pillow, ffmpeg, and tools/ prepared
set -e; O=$(realpath -m "$1"); BOOT=$(realpath -m "${BOOT:-pac-n10.bin}"); shift; cd "$(dirname "$0")"; B=$(mktemp -d)
[ -n "$NOFILM" ] || PYTHONDONTWRITEBYTECODE=1 python3 film.py "$O"
"${LLVM_MOS:?}/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -mcpu=moshuc6280 -nostartfiles -O2 -Wno-empty-body -Wno-shift-count-overflow -fno-lto -fno-unroll-loops "$@" -T pce.ld start.S show.c -Wl,-Map="$B/map" -o "$B/game.bin"; [ -z "$MAP" ] || cp "$B/map" "$MAP"
python3 -I - "$B/game.bin" "$BOOT" <<'P'
import sys
p=open(sys.argv[1],'rb').read(); assert len(p)==32768,len(p); open(sys.argv[2],'wb').write(p[24576:]+p[:24576]+bytes(524288-32768)) # the page with the beginning comes first
P
