#!/bin/bash
# build.sh mv OUT [-DPART=n] : needs sdcc, python3, python3-pil
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 genmv.py ${AT:-0x3CC0}
sdasz80 -o start.rel start.s
sdcc -mz80 ${OPT:---opt-code-size} --max-allocs-per-node ${ALLOCS:-3000} --disable-warning 85 --disable-warning 158 --disable-warning 110 --disable-warning 154 --disable-warning 126 --disable-warning 94 --disable-warning 84 "$@" -c tile.c -o tile.rel
sdcc -mz80 --no-std-crt0 --code-loc 0x0200 --data-loc 0xA000 start.rel tile.rel -o game.ihx
python3 -I - "$O" ${AT:-0x3CC0} <<'P'
import sys
AT=int(sys.argv[2],0)
b=bytearray(0x6000); top=0
for l in open('game.ihx'):
    r=bytes.fromhex(l[1:].strip())
    if r[3]==0 and r[0]: a=r[1]<<8|r[2]; b[a:a+r[0]]=r[4:4+r[0]]; top=max(top,a+r[0])
assert top<=AT,hex(top); print("program",top); d=open('data.bin','rb').read(); b[AT:AT+len(d)]=d; open(sys.argv[1],'wb').write(b)
P
grep -E "s__DATA|l__DATA|l__INITIALIZED" game.map
