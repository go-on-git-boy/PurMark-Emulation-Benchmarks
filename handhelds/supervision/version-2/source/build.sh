#!/bin/bash
# build.sh sv OUT [-DPART=n] : needs llvm-mos (LLVM_MOS=its folder), python3, Pillow
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
"${LLVM_MOS:?}/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -mcpu=mosw65c02 -nostartfiles -w -Os -fno-lto -fno-unroll-loops -fno-inline-functions "$@" -T sv.ld start.S tile.c -Wl,-Map=map -o game.bin
python3 -I - "$O" <<'P'
import sys
p=open('game.bin','rb').read(); d=open('data.bin','rb').read(); assert len(p)==28672 and len(d)==7*16384,(len(p),len(d)); a=6*16384+4096; assert not any(d[a:]); open(sys.argv[1],'wb').write(d[:a]+p)
P
