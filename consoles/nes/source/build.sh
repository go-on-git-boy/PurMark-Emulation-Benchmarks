#!/bin/bash
# build.sh OUT.nes [-DPART=n] : needs llvm-mos (LLVM_MOS=its folder), python3, python3-pil, python3-numpy
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; mkdir -p build
[ -n "$KEEP" ] || ${PYTHON:-python3} gen.py
M=$(( $(stat -c %s music.bin)/8192 )); printf 'BANK_N = %d\nBANK_O = 40\n' $M > build/banks.s
sed -n 's/^#define \([A-Z]*\) *\([0-9]*\).*/\1 = \2/p' load.h > build/load.s
"$LLVM_MOS/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -nostartfiles -w -O3 -fnonreentrant "$@" -DBANK_ROAD=$((M+1)) -DBANK_FILM=$((M+5)) -T nes.ld start.s main.c -Wl,-Map=build/map -o build/game.bin
${PYTHON:-python3} - "$O" $M <<'P'
import sys
p=open('build/game.bin','rb').read(); assert len(p)==7*8192,len(p); M=int(sys.argv[2]); R=bytearray(b'\xff'*(64*8192))
def put(k,b): R[k*8192:k*8192+len(b)]=b
put(0,open('music.bin','rb').read()); put(M,open('noise.bin','rb').read()); put(M+1,open('road.bin','rb').read()); put(M+5,open('film.bin','rb').read()); assert M+8<=40; put(40,p[:5*8192]); put(62,p[5*8192:])
open(sys.argv[1],'wb').write(b'NES\x1a'+bytes([32,32,0x41,0x08,0,0,7,0,0,0,0,0])+bytes(R)+open('chr.bin','rb').read())
P
