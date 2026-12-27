#!/bin/bash
# build_gb.sh OUT.gb : needs sdcc and python3. Runs in the folder that make.py wrote
set -e; T=$(mktemp -d); MB=$(( ($(stat -c %s music.bin)+16383)/16384 )); sdasgb -g -o $T/start.rel start_gb.s
sdcc -msm83 --opt-code-speed --max-allocs-per-node 8000 $DEF -DBANK_FILM=$((1+MB)) '-DCONSOLE_C="console_gb.c"' -c show.c -o $T/show.rel 2>&1 | grep -v 'warning' | grep -i error && exit 1
sdcc -msm83 --no-std-crt0 --code-loc 0x0200 --data-loc 0xC000 $T/start.rel $T/show.rel -o $T/game.ihx
python3 -I - "$1" $T/game.ihx $MB <<'P'
import sys
b=bytearray(b'\xff'*65536); top=0
for l in open(sys.argv[2]):
    n,a,t=int(l[1:3],16),int(l[3:7],16),int(l[7:9],16)
    if t==0: b[a:a+n]=bytes.fromhex(l[9:9+2*n]); top=max(top,a+n) if a<0xC000 else top
assert top<0x4000,f'program too long: {top}'; m=open('music.bin','rb').read(); m+=b'\xff'*(int(sys.argv[3])*16384-len(m)); r=bytearray(b[:16384])+m+open('film.bin','rb').read(); n=32768; k=0
while n<len(r): n*=2; k+=1
r+=b'\xff'*(n-len(r)); r[0x104:0x134]=bytes(48) # the maker's picture is copyrighted and stays empty: a real console refuses the game, emulators don't mind
r[0x134:0x144]=b'PURMARK'.ljust(16,b'\0'); r[0x144:0x14D]=bytes([0,0,0,0x19,k,0,1,0x33,0]); r[0x14D]=(-sum(r[0x134:0x14D])-25)&255; r[0x14E:0x150]=b'\0\0'; r[0x14E:0x150]=(sum(r)&65535).to_bytes(2,'big'); open(sys.argv[1],'wb').write(r); print('program',top,'bytes, game',n//1024,'KB')
P
rm -r $T
