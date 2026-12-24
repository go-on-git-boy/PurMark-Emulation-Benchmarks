#!/bin/bash
# build.sh lynx OUT [-DPART=n] : needs llvm-mos (LLVM_MOS=its folder), cc65, python3, Pillow
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
"${LLVM_MOS:?}/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -mcpu=mosw65c02 -nostartfiles -w -O2 -fno-lto -fno-unroll-loops -fno-inline-functions "$@" -T lynx.ld start.S tile.c -Wl,-Map=map -o game.bin
ca65 -t lynx boot.s -o boot.o; cp "$(cl65 --print-target-path)/../cfg/lynx.cfg" boot.cfg; sed -i 's/\$BE38 - __STACKSIZE__/$BE00/' boot.cfg; ld65 -C boot.cfg boot.o lynx.lib -o boot.lnx
python3 -I - "$O" <<'P'
import sys
b=open('boot.lnx','rb').read(); d=open('data.bin','rb').read(); h=bytearray(b[:64]); h[10:42]=b"BENCHMARK".ljust(32,b"\0"); h[42:58]=bytes(16); b=b[64:]; assert len(b)<=65536
r=b+bytes(65536-len(b))+d; assert len(r)<=262144; open(sys.argv[1],'wb').write(h+r+bytes(262144-len(r))); print("program",len(b))
P
