#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs 6809tools (cmoc 0.1.67, lwtools), gcc (its preprocessor), python3 with Pillow and pycparser. -DPART=0 to 3 repeats one scene without an end, for measuring
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Thomson MO5 Benchmark.m5}"); shift || true; C=common; [ -d common ] || C=../common
T=$(mktemp -d); cp $C/{game.c,music.c,gen.py,letters.py} ./* $T/ 2>/dev/null || true; cd $T
python3 gen.py 256 160 32 96 1 > data.c; python3 tables.py data.c data.s
sed -i 's/ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT)/ch==EXPECT_H\&\&ck==EXPECT_L/' game.c
for f in game music plat; do gcc -E -P -I. "$@" $f.c -o $f.i; python3 widen.py $f.i ${f}_.c; cmoc --no-relocate -O2 -S ${f}_.c 2>&1 | grep -v "warning" || true; sed -i -E 's/^(\t(LD|ST|ADD|SUB|CMP|AND|OR|EOR|INC|DEC|CLR|TST|COM|NEG|LSL|LSR|ASR|ROL|ROR)[A-Z]*\t_[A-Za-z0-9_]+(\+[0-9]+)?),PCR/\1/; s/^\tLEAX\t(_[A-Za-z0-9_]+(\+[0-9]+)?),PCR/\tLDX\t#\1/' ${f}_.s; lwasm -f obj -o ${f}_.o ${f}_.s; done
for f in start draw6809 maths data; do lwasm -f obj -o $f.o $f.s; done; lwasm -f raw -o boot.bin boot.s
lwlink --format=decb --script=link.txt --map=g.map -o g.bin start.o game_.o music_.o plat_.o draw6809.o maths.o data.o
python3 pack.py g.bin boot.bin "$O"; [ -z "$MAP" ] || cp g.map "$MAP"; cd /; rm -r $T
