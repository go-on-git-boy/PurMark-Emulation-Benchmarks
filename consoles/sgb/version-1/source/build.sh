#!/bin/bash
# build.sh OUT.gb [-DPART=n] : needs sdcc, python3, python3-pil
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
b[0x104:0x108]=bytes([0xCE,0xED,0x66,0x66]) # mGBA knows a Game Boy program by these four
b[0x134:0x143]=b'SGB BENCHMARK'.ljust(15,b'\0'); b[0x147]=0x19; b[0x148]=2; b[0x14A]=1; b[0x146]=3; b[0x14B]=0x33; # for the Super Game Boy
b[0x14C]=0; c=0
for v in b[0x134:0x14D]: c=c-v-1&255
b[0x14D]=c; s=sum(b[:0x14E])+sum(b[0x150:])&65535; b[0x14E]=s>>8; b[0x14F]=s&255; open(sys.argv[1],'wb').write(b); print('program',top,'of 32768')
P
