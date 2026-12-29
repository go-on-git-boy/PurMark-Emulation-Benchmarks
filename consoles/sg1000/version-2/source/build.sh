#!/bin/bash
# build.sh sg OUT [-DPART=n] : needs sdcc, python3, python3-pil
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gensg.py
sdasz80 -o start.rel start.s
sdcc -mz80 --opt-code-speed --max-allocs-per-node ${ALLOCS:-3000} --disable-warning 85 --disable-warning 158 --disable-warning 110 --disable-warning 154 --disable-warning 126 --disable-warning 94 --disable-warning 84 "$@" -c tile.c -o tile.rel
sdcc -mz80 --no-std-crt0 --code-loc 0x0200 --data-loc 0xC000 start.rel tile.rel -o game.ihx
python3 -I - "$O" <<'P'
import sys
b=bytearray(49152); top=0
for l in open('game.ihx'):
    r=bytes.fromhex(l[1:].strip())
    if r[3]==0 and r[0]: a=r[1]<<8|r[2]; b[a:a+r[0]]=r[4:4+r[0]]; top=max(top,a+r[0])
assert top<=0x5400,hex(top); print("program",top); d=open('data.bin','rb').read(); b[0x5400:0x5400+len(d)]=d; open(sys.argv[1],'wb').write(b)
P
grep -E "s__DATA|l__DATA|l__INITIALIZED" game.map
