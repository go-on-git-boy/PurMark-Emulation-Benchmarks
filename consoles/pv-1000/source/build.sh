#!/bin/bash
# build.sh pv OUT.bin [-DPART=n] : needs sdcc, python3, python3-pil
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
sdasz80 -l -o start.rel start.s
sdcc -mz80 ${OPT:---opt-code-size} --max-allocs-per-node ${ALLOCS:-3000} --disable-warning 85 --disable-warning 158 --disable-warning 110 --disable-warning 154 --disable-warning 126 --disable-warning 94 --disable-warning 84 "$@" -c tile.c -o tile.rel
sdcc -mz80 --no-std-crt0 --code-loc 0x4050 --data-loc 0xBC00 start.rel tile.rel -o game.ihx
python3 -I - "$O" <<'Q'
import sys
b=bytearray(open('data.bin','rb').read())+bytes(0x4000); assert len(b)==0x8000; top=0
for l in open('game.ihx'):
    r=bytes.fromhex(l[1:].strip())
    if r[3]==0 and r[0]:
        a=r[1]<<8|r[2]; assert a+r[0]<=0x8000,"too long "+hex(a)
        for i in range(r[0]):
            if a+i<0x4000: assert (a+i)%32<8 or 0x38<=a+i<0x3B
        b[a:a+r[0]]=r[4:4+r[0]]; top=max(top,a+r[0])
print("program up to",hex(top)); open(sys.argv[1],'wb').write(b)
Q
grep -E "s__DATA|l__DATA|l__INITIALIZED" game.map
