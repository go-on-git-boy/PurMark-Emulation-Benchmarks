#!/bin/bash
# build.sh OUT.bin [-DPART=n] : needs sdcc and python3. BOOT=astrocde.zip writes the start file too
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; cp *.py *.c *.h *.s *.txt $B/; cd $B
python3 gen.py $(cat check.txt)
sdasz80 -l -o start.rel start.s; sdasz80 -l -o maze.rel maze.s
for f in main scene0 scene1 scene2 scene3 pages; do o=--opt-code-speed; [ $f = scene3 -o $f = pages ] && o=--opt-code-size; sdcc -mz80 $o --max-allocs-per-node ${ALLOCS:-3000} --disable-warning 85 --disable-warning 110 --disable-warning 126 --disable-warning 158 "$@" -c $f.c -o $f.rel & done; wait
sdcc -mz80 --no-std-crt0 --code-loc 0x2060 --data-loc 0x4E10 -Wl-b_B0=0x13000 -Wl-b_B1=0x23000 -Wl-b_B2=0x33000 -Wl-b_B3=0x43000 -Wl-b_MAZE=0x2F00 -Wl-b_B4=0x53000 -Wl-u start.rel main.rel scene0.rel scene1.rel scene2.rel scene3.rel pages.rel maze.rel -o game.ihx
python3 -I - "$O" <<'Q'
# a 256 KB cartridge: 64 parts of 4 KB for 3000-3FBF, the last one is always at 2000-2FFF
import sys
b=bytearray(b"\xff"*0x40000); top={}; hi=0
for l in open('game.ihx'):
    r=bytes.fromhex(l[1:].strip())
    if r[3]==4: hi=(r[4]<<8|r[5])<<16
    if r[3]==0 and r[0]:
        a=hi+(r[1]<<8|r[2])
        if a>=0x10000: n=(a>>16)-1; f=(a&0xFFFF)-0x3000; lim=0xFC0
        elif a<0x4000: n=63; f=a-0x2000; lim=0x1000
        else: continue
        assert 0<=f and f+r[0]<=lim,(n,hex(f+r[0]))
        for i in range(r[0]): assert b[n*0x1000+f+i]==255 or b[n*0x1000+f+i]==r[4+i],"two things in one place"
        b[n*0x1000+f:n*0x1000+f+r[0]]=r[4:4+r[0]]
        if not(n==63 and f>=0xF00): top[n]=max(top.get(n,0),f+r[0])
print("used:",{k:hex(v) for k,v in sorted(top.items())}); open(sys.argv[1],'wb').write(b)
Q
[ -z "$BOOT" ] || python3 mkstart.py "$BOOT"
