#!/bin/bash
# build.sh OUT.zip [-DPART=n] : needs llvm-mos (LLVM_MOS=its folder), python3 with Pillow and numpy. The zip has the name and the file that MAME looks for
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; cp *.* $B/; cd $B; export PYTHONDONTWRITEBYTECODE=1
[ -n "$KEEP" ] || python3 gen.py xav
"${LLVM_MOS:?}/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -mcpu=mos6502 -nostartfiles -w -O2 -fno-lto -fno-unroll-loops -fno-inline-functions "$@" -T xav.ld start.S tile.c -Wl,-Map=map -o game.bin
python3 -I - "$O" <<'P'
import sys,zipfile
p=open('game.bin','rb').read(); assert len(p)==32768,len(p); d=open('data.bin','rb').read(); b=(b'\xff'*32768+p+d).ljust(1<<23,b'\xff'); assert len(b)==1<<23
z=zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED); i=zipfile.ZipInfo('xavixtennis.bin'); z.writestr(i,b,zipfile.ZIP_DEFLATED); z.close()
P
grep -E "^ *[0-9a-f]+ +[0-9a-f]+ +[0-9a-f]+ +[0-9]+ +\.(data|bss|text|zp)" map | head
