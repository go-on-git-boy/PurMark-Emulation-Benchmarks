#!/bin/bash
# build_sms.sh OUT.sms : needs sdcc and python3. Runs in the folder that make.py wrote
set -e; T=$(mktemp -d); MB=$(( ($(stat -c %s music.bin)+16383)/16384 )); sdasz80 -g -o $T/start.rel start_sms.s; sdasz80 -g -o $T/logic.rel logic_z80.s
sdcc -mz80 --opt-code-speed --max-allocs-per-node 8000 $DEF -DMOVE -DPULL -DBANK_FILM=$((1+MB)) '-DCONSOLE_C="console_sms.c"' -c show.c -o $T/show.rel 2>&1 | grep -v 'warning' | grep -i error && exit 1
sdcc -mz80 --no-std-crt0 --code-loc 0x0180 --data-loc 0xC000 $T/start.rel $T/show.rel $T/logic.rel -o $T/game.ihx
python3 -I - "$1" $T/game.ihx $MB <<'P'
import sys
b=bytearray(b'\xff'*65536); top=0
for l in open(sys.argv[2]):
    n,a,t=int(l[1:3],16),int(l[3:7],16),int(l[7:9],16)
    if t==0: b[a:a+n]=bytes.fromhex(l[9:9+2*n]); top=max(top,a+n) if a<0xC000 else top
assert top<0x3FF0,f'program too long: {top}'; m=open('music.bin','rb').read(); m+=b'\xff'*(int(sys.argv[3])*16384-len(m)); r=bytearray(b[:16384])+m+open('film.bin','rb').read(); n=32768
while n<len(r): n*=2
r+=b'\xff'*(n-len(r)); size={32768:12,65536:14,131072:15,262144:0,524288:1,1048576:2}.get(n,2); r[0x7FF0:0x7FFA]=b'TMR SEGA  '; r[0x7FFF]=0x40|size; open(sys.argv[1],'wb').write(r); print('program',top,'bytes, game',n//1024,'KB')
P
rm -r $T
