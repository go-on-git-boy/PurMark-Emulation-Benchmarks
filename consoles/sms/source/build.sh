#!/bin/sh
# build.sh sms|gg OUT [PART] : makes the game. Needs sdcc 4.2, python3 with numpy, scipy, pillow. pictures: python3 build.py sms|gg (a Dreamcast renderer, see NOTES.md) then pack.py; sound: sound.py, cutmusic.py
set -e
G=0; [ $1 = gg ] && G=1; T=16; [ $1 = gg ] && T=15; D=obj-$1$3; mkdir -p $D
python3 kern.py $1 0 0 $T >$D/k.log 2>&1; mv kernel.s $D/kernel.s; cp $1/data.h $D/; cp start.s fast.s main.c load.h $D/; cp $1/expect.h $D/expect.h 2>/dev/null || echo "#define EXPECT 0" >$D/expect.h
cd $D; rm -f game.ihx; { echo "BANK_MUSIC=2"; echo "BANK_PICS=62"; echo "SPR_REG=0xFF"; echo "GG=$G"; } >defs.s
sdasz80 -g -o start.rel start.s
sdcc -mz80 --reserve-regs-iy --opt-code-speed --max-allocs-per-node 20000 -DGG=$G $X ${3:+-DPART=$3} "-DSPLIT(n)=((n)/2-1-2*$G)" -c main.c -o main.rel
sdcc -mz80 --no-std-crt0 --code-loc 0x0200 --data-loc 0xC000 start.rel main.rel -o game.ihx || test -s game.ihx
cd ..; python3 rom.py $1 $D/game.ihx $2
