#!/bin/bash
# build.sh OUT.md0 [-DPART=n] : needs sdcc, python3, python3-pil
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=${BUILD:-build}; mkdir -p $B
[ -n "$KEEP" ] || python3 gen.py 2>/dev/null
sdasgb -o $B/start.rel start.s; sdasgb -o $B/tables.rel tables.s
sdcc -msm83 --opt-code-speed --max-allocs-per-node "${ALLOCS:-2000}" --disable-warning 85 --disable-warning 158 --disable-warning 110 --disable-warning 154 --disable-warning 126 --disable-warning 182 "$@" -c main.c -o $B/main.rel
sdcc -msm83 --no-std-crt0 --code-loc 0x0F00 --data-loc 0xC7E0 $B/start.rel $B/tables.rel $B/main.rel -o $B/game.ihx
python3 -I - "$O" $B <<'P'
import sys
b=bytearray(32768); top=0
for l in open(sys.argv[2]+'/game.ihx'):
    r=bytes.fromhex(l[1:]); 
    if r[3]==0 and r[0]: a=r[1]<<8|r[2]; b[a:a+r[0]]=r[4:4+r[0]]; top=max(top,a+r[0])
print("top",hex(top)); assert len(b)==32768 and top<=32768; b+=open('data.bin','rb').read(); b+=bytes(131072-len(b))
open(sys.argv[1],'wb').write(b); print('program',top,'of 32768')
P
