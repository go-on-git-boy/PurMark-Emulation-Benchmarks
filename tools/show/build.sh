#!/bin/bash
# build.sh [DREAMCAST_SOURCE] : makes the renderer (out/host: as it is, out/hostp: as clean pixel art) and out/describe from the Dreamcast game's own source. About 20 seconds, needs gcc and python3
set -e; cd "$(dirname "$0")"; DC=$(realpath "${1:-${DC:?give the folder consoles/dreamcast/source}}"); W=$(mktemp -d); cp render/* describe.c "$W"; mkdir -p out; O=$PWD/out; cd "$W"
cp host0.c host.c; python3 make.py "$DC"; python3 patch.py; python3 words.py; sed -i 's/LT_/LT/g; /#define LT LT/d' host.c
C="gcc -O3 -march=native -ffast-math -w -fno-strict-aliasing"; $C host.c -o "$O/host" -lm & 
grep -o 'static u32 mixin.*' "$DC/card.h" | head -1 > build/mixin.h
# the description is calculated exactly like the console does it: single precision, rounding to zero, no shortcuts
for o in "-Os -ffast-math" "-O2 -ffast-math -fno-associative-math" "-O2 -ffast-math" "-O0"; do gcc $o -ffp-contract=off -msse2 -mfpmath=sse -w -fno-strict-aliasing describe.c -o "$O/describe" -lm 2>/dev/null || continue; [ "$("$O/describe" check)" = D4CAB48B ] && break; done &
cp -r build host.c "$O/" ; wait; python3 plain.py; $C host.c -o "$O/hostp" -lm; cp "$DC/font.h" "$DC/letters.py" "$O/"; M=$(find "$DC/../../../handhelds/gba/source" "$DC/../../gba/source" -maxdepth 1 -name music.wav 2>/dev/null | head -1); [ -n "$M" ] && cp "$M" "$O/music.wav" || echo "no music.wav beside the source: games with recorded sound need MUSIC=file"; rm -rf "$W"; [ -x "$O/describe" ] && [ -x "$O/host" ]
