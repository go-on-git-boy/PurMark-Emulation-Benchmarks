#!/bin/bash
# build.sh OUTDIR [-DPART=n] : the disc and its start file. Needs llvm-mos (LLVM_MOS), python3 with numpy, ffmpeg. The data come from enc.py (CD=1) in DATA, the song is SONG
set -e; O=$(realpath -m "$1"); shift; mkdir -p "$O"; cd "$(dirname "$0")"; B=$(mktemp -d); D=$(realpath ${DATA:-../outc}); S=$(realpath ${SONG:-../sound/song-quiet.wav}); cp ../game/* $B/; cp -f * $B/; cd $B; N="${NAME:-TurboGrafx-CD Benchmark}"
: ${LLVM_MOS:?}
C="$LLVM_MOS/bin/clang --config $LLVM_MOS/bin/mos-common.cfg -mcpu=moshuc6280 -nostartfiles -w -fno-lto"
python3 disc.py 1 $D; python3 needs.py font.h
python3 - $D <<'P'
import pickle,sys
d=pickle.load(open(sys.argv[1]+'/info','rb')); f=lambda b:'{%d,0x%04X}'%(b[0],b[1]|b[2]<<8)
s=','.join('{%s,%s,%d,%d,%d,%d}'%(f(i['start']),f(i['pal']),i['ninit'],i['steps'],i['slots'],i['nb']) for i in (d['info'][n] for n in 'tfrcbe'))
open('data.h','w').write('static const Scene scenes[6]={%s};\n/* where a scene lies in the Arcade Card, and its pages of 8 KB */\nstatic const struct { u32 at; u8 banks; } segs[4]={%s};\n#define DIGITS %dUL /* tile number of the first digit */\n#define DIGITS_AT 1990 /* their place in the picture memory */\n#define GOLD 0x1BA\n#define BONE 0x1FD\n'%(s,','.join('{%d,%d}'%q for q in d['segs']),d['digits'])+'''static void card(u32); static void digits(void) { u8 i,k; card(DIGITS*32); for (i=0;i<34;i++) { at((DIGITS_AT+i)*16); for (k=0;k<16;k++) { VDC(2)=P8(0x1A00); VDC(3)=P8(0x1A00); } } }
''')
P
$C -O2 -nostdlib -T card.ld card.S -o card.bin; $C -O2 -nostdlib -T load.ld load.S -o load.bin
$C -Os -DCD "$@" -T pce.ld engine.S main.c -Wl,-Map=map -o game.bin
python3 music.py $S music.raw; python3 disc.py 2 $D game.bin music.raw "$O/$N.cue"
python3 -c "import sys; c=open('card.bin','rb').read(); open(sys.argv[1],'wb').write(c+bytes(262144-len(c)))" "$O/gexpress.pce"
rm -r $B
