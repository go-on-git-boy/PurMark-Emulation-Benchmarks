#!/bin/bash
# build.sh OUT.pce [-DPART=n] : needs llvm-mos (LLVM_MOS), python3. The data (stream.bin, big.bin, info) come from enc.py in DATA
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); cp * $B/; D=$(realpath ${DATA:-../out}); cd $B
: ${LLVM_MOS:?}
python3 - $D <<'E'
import pickle,sys
d=pickle.load(open(sys.argv[1]+'/info','rb')); f=lambda b:'{%d,0x%04X}'%(b[0],b[1]|b[2]<<8)
s=','.join('{%s,%s,%d,%d,%d,%d}'%(f(i['start']),f(i['pal']),i['ninit'],i['steps'],i['slots'],i['nb']) for i in (d['info'].get(n) or list(d['info'].values())[0] for n in 'tfrcbe'))
open('data.h','w').write('static const Scene scenes[6]={%s};\n#define MUSIC_BANK %d\n#define DIGITS %d /* tile number of the first digit */\n#define DIGITS_AT 1990 /* their place in the picture memory */\n#define GOLD 0x1BA\n#define BONE 0x1FD\n'%(s,d['music']>>13,d['digits'])+'''static void digits(void) { u8 i,k; const u8* p; u16 n=DIGITS; for (i=0;i<34;i++,n++) { k=n>>8; DI; { extern ZP u8 curpart; curpart=k>>6; P8(0xFFF0+(k>>6))=0; } __asm__ volatile("tam #16":"+a"((u8){(k&63)+64})); EI; p=(const u8*)(0x8000+((n&255)<<5)); at((DIGITS_AT+i)*16); for (k=0;k<16;k++) { VDC(2)=*p++; VDC(3)=*p++; } } }
''')
E
"${LLVM_MOS:?}/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -mcpu=moshuc6280 -nostartfiles -w -Os -fno-lto $X "$@" -T pce.ld engine.S main.c -Wl,-Map=map -o game.bin
python3 -I - "$O" $D <<'E'
import sys
p=open('game.bin','rb').read(); assert len(p)==24576,len(p); s=open(sys.argv[2]+'/stream.bin','rb').read(); b=open(sys.argv[2]+'/big.bin','rb').read()
assert len(s)<=524288-24576,len(s); assert len(b)<=2097152,len(b)
open(sys.argv[1],'wb').write(p[16384:]+p[:16384]+s+bytes(524288-24576-len(s))+b+bytes(2097152-len(b)))
E
grep -E " \.(text|data|bss|zp)$" map | head; [ -n "$KEEPMAP" ] && cp map $KEEPMAP; rm -r $B
