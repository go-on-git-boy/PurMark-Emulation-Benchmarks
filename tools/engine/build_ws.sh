#!/bin/bash
# build_ws.sh OUT.ws|OUT.wsc [-dPART=n] : needs Open Watcom 2 (WATCOM=its folder), nasm and python3. Runs in the folder that make.py wrote
set -e; O=$1; shift; T=$(mktemp -d); export WATCOM=${WATCOM:?the folder of Open Watcom 2}; export INCLUDE=$WATCOM/h; W=$WATCOM/binl64
case "$O" in *.wsc) C=-dCOLOR; Y=1;; *) C=; Y=0;; esac
# grey: a byte of the recording every LINES_A_SAMPLE lines of 1/12000 s; a step of the game is 200 lines
# where the recording will stand in the address space: in front of the program's 64 KB
LINES_A_SAMPLE=$((12000/($(stat -c %s music.bin)/46))); B=$(( ($(stat -c %s music.bin)+65535)/65536 )); AT=$(( 0xF0000-B*65536 )); N=$(stat -c %s music.bin)
if [ $Y = 0 ]; then A="-dGREY -dLINES=$((200/LINES_A_SAMPLE))"; else A=; fi
printf '#define MUSIC_AT %dul\n#define RATE_BITS 2\n#define LINES_A_SAMPLE %d\n' $AT $LINES_A_SAMPLE > where.h
nasm -f obj $A start_ws.asm -o $T/start.obj
$W/wcc -q -1 -mc -ox -s -zl -zls -zc -zq -zt32767 -w1 $C -dSPACED -dCONSOLE_C='"console_ws.c"' -dmain=game_main -fi=where.h "$@" -i=. -fo=$T/show.obj show.c
$W/wlink option quiet, nodefaultlibs, map=$T/game.map, start=start name $T/game.exe format dos output raw offset=0xF0000 file $T/start.obj, $T/show.obj library $WATCOM/lib286/dos/clibc.lib order clname DATA segaddr=0 offset=0 noemit clname BSS noemit clname CODE segaddr=0xF000 offset=0
python3 -I - "$O" $T/game.exe $B $Y <<'P'
import sys
p=open(sys.argv[2],'rb').read(); assert len(p)<0xFFF0,f'program too long: {len(p)}'; f=open('film.bin','rb').read(); m=open('music.bin','rb').read(); mb=int(sys.argv[3])*65536
n=131072; code=0
while n<len(f)+mb+65536: n*=2
code={131072:0,262144:1,524288:2,1048576:3,2097152:4,4194304:6,8388608:8,16777216:9}[n]
r=bytearray(n); r[:len(f)]=f; r[n-65536-mb:n-65536-mb+len(m)]=m; r[n-65536:n-65536+len(p)]=p
r[-16:]=bytes((0xEA,0,0,0,0xF0,0,0,int(sys.argv[4]),1,1,code,0,4,0,0,0)); s=sum(r[:-2])&65535; r[-2:]=bytes((s&255,s>>8)); open(sys.argv[1],'wb').write(r); print('program',len(p),'bytes, film',len(f)//1024,'KB, game',n//1024,'KB')
P
grep -E "^_DATA|_DATA +DATA|_BSS " $T/game.map | head -3; rm -r $T
