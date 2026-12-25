#!/bin/bash
# build.sh uw8 OUTFILE : Ubuntu 24.04 with python3, numpy, clang and lld (18.1)
set -e; [ "$1" = uw8 ] || { echo "only uw8: WASM-4 has its own folder"; exit 1; }; H=$(cd "$(dirname "$0")"; pwd); K=$1; O=$(realpath -m "$2"); W=$(mktemp -d); python3 "$H/gen.py" $K "$W"
A="--target=wasm32 -mcpu=mvp -O2 -nostdlib -ffreestanding -fno-builtin -I$W -c -o $W/b.o"; LD=$(command -v wasm-ld || command -v wasm-ld-18); Z="--no-entry --import-memory --strip-all $W/b.o"
if [ $K = w4 ]; then clang $A -DW4 "$H/bench.c"; $LD $Z -o "$O" --initial-memory=65536 --max-memory=65536 --global-base=9632 -z stack-size=3072 --stack-first
else clang $A "$H/bench.c"; $LD $Z -o "$O" --initial-memory=262144 --max-memory=262144 --global-base=90112 -z stack-size=8192; fi
ls -l "$O"
