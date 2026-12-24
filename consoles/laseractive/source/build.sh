#!/bin/bash
# build.sh OUT.mmi : the disc, and the start file with the game as $BOOT (pac-n10.bin). Needs llvm-mos (LLVM_MOS=its folder), python3, Pillow
set -e; O=$(realpath -m "$1"); BOOT=$(realpath -m "${BOOT:-pac-n10.bin}"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$NOFILM" ] || python3 film.py "$O" & P=$!; python3 gen.py la
"${LLVM_MOS:?}/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -mcpu=moshuc6280 -nostartfiles -w -O2 -fno-lto -fno-unroll-loops -fno-inline-functions "$@" -T pce.ld start.S tile.c -Wl,-Map=map -o game.bin
python3 -I - "$BOOT" <<'P'
import sys
p=open('game.bin','rb').read(); assert len(p)==32768,len(p); d=open('data.bin','rb').read()
b=p[24576:]+p[:24576]+d; n=524288; assert len(b)<=n; open(sys.argv[1],'wb').write(b+bytes(n-len(b))) # the page with the beginning comes first
P
[ -z "$P" ] || wait $P
