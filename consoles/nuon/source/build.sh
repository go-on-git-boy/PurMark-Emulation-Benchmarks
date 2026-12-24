#!/bin/bash
# build.sh nu OUT.cof [-DPART=n] : needs the Nuon tools (github.com/cubanismo/nuon-sdk; NUONSDK = its folder), 32-bit C library (libc6-i386), python3, Pillow. Nothing of the tools gets into the game
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h ../fb/fb.h); do [ -f "$f" ] && cp "$f" $B/; done; . $NUONSDK/env.sh > /dev/null; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
mgcc -O2 -mreopt -fno-common -w "$@" -c tile.c -o tile.o; mgcc -c start.s -o start.o
vmld -e __go -T intdata=0x20100c00:0x80 -B 0x80010000 -o game.cof start.o tile.o </dev/null
python3 coff.py game.cof data.bin "$O" 0x80200000
