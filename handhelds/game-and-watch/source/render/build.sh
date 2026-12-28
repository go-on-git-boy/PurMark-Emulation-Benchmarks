#!/bin/bash
# build.sh OUTFILE : makes the program that draws the Dreamcast game's own pictures on this computer, from ../dreamcast and the two files here. Needs gcc and python3
set -e; H=$(cd "$(dirname "$0")"; pwd); O=$(realpath -m "$1"); W=$(mktemp -d); trap 'rm -rf "$W"' EXIT; cp "$H/host0.c" "$H/make.py" "$H/patch.py" "$H/words.py" "$W"; cd "$W"
cp host0.c host.c; python3 make.py "$H/../dreamcast"; python3 patch.py; python3 words.py; sed -i 's/LT_/LT/g; /#define LT LT/d' host.c
gcc -O3 -msse2 -mfpmath=sse -ffp-contract=off -w -fno-strict-aliasing host.c -o "$O" -lm
