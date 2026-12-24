#!/bin/bash
# build.sh pce|sgx OUT [-DPART=n] : needs llvm-mos (LLVM_MOS=its folder), python3, Pillow
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
D=; [ $Y = sgx ] && D=-DSGX
"${LLVM_MOS:?}/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -mcpu=moshuc6280 -nostartfiles -w -O2 -fno-lto -fno-unroll-loops -fno-inline-functions $D "$@" -T pce.ld start.S tile.c -Wl,-Map=map -o game.bin
python3 -I - "$O" <<'P'
import sys
p=open('game.bin','rb').read(); assert len(p)==32768,len(p); d=open('data.bin','rb').read()
b=p[24576:]+p[:24576]+d; n=262144; assert len(b)<=n; open(sys.argv[1],'wb').write(b+bytes(n-len(b))) # the page with the beginning comes first
P
