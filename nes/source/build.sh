#!/bin/bash
# build.sh OUT.nes [-DPART=n] : needs llvm-mos (LLVM_MOS=its folder), python3, python3-pil
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; mkdir -p build
[ -n "$KEEP" ] || python3 gen.py
"$LLVM_MOS/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -nostartfiles -w -O3 "$@" -T nes.ld start.s main.c -Wl,-Map=build/map -o build/game.bin
python3 -c "import sys; p=open('build/game.bin','rb').read(); assert len(p)==32768,len(p); open(sys.argv[1],'wb').write(b'NES\x1a'+bytes([2,32,0x41,0x08,0,0,7,0,0,0,0,0])+p+open('chr.bin','rb').read())" "$O"
