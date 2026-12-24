#!/bin/bash
# build-coleco.sh OUT.col [-DPART=n] [-DTIME] : needs sdcc, python3
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); cp *.* $B/; cd $B
cp names_c.h names.h; python3 gen.py coleco tables.c; sdasz80 -o start.rel start.z80
for f in game tables; do sdcc -mz80 --opt-code-speed --max-allocs-per-node 3000 --disable-warning 85 --disable-warning 110 --disable-warning 126 --disable-warning 158 --disable-warning 154 "$@" -c $f.c -o $f.rel; done
sdcc -mz80 --no-std-crt0 --code-loc 0x8200 --data-loc 0x7000 start.rel game.rel tables.rel -o game.ihx
python3 - "$O" <<'P'
import sys
b=bytearray(b'\xff'*32768); top=0
for l in open('game.ihx'):
    r=bytes.fromhex(l[1:])
    if r[3]==0 and r[0]: a=(r[1]<<8|r[2])-0x8000; assert a>=0; b[a:a+r[0]]=r[4:4+r[0]]; top=max(top,a+r[0])
assert len(b)==32768; open(sys.argv[1],'wb').write(b); print('program',top,'of 32768')
P
[ -z "$KEEP" ] || cp game.map game.rst *.lst "$KEEP"/; grep -E "^ .*(l__DATA|l__BSS|s__BSS|s__DATA)" game.map | head; cd /; rm -r $B
