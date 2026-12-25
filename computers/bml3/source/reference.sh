#!/bin/bash
# reference.sh : the check number as a PC calculates it, with gcc and another way of drawing
set -e; F="$*"; cd "$(dirname "$0")"; C=common09; [ -d $C ] || C=../common09; T=$(mktemp -d); cp $C/{game.c,gen.py,letters.py,reference.c} ./*.h $T/
sed 's/typedef unsigned int u16; typedef int s16; typedef unsigned int u32; typedef int s32/typedef unsigned short u16; typedef short s16; typedef unsigned u32; typedef int s32/; s/^#define IDLE.*/#define IDLE done()\nvoid done(void);/' plat.h > $T/plat.h
cd $T; python3 gen.py 256 160 32 96 1 > data.c; gcc -w -O1 $F -I. reference.c -o ref; ./ref; cd /; rm -r $T
