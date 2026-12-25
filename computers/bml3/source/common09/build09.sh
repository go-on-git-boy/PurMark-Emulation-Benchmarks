# build09.sh : for the machines with a 6809; called from the machine's folder with OUT and the flags. Needs cmoc 0.1.67 and lwtools (https://github.com/8bitworkshop/6809tools), gcc (its preprocessor), python3 with Pillow and pycparser
set -e; export PATH=$HOME/w/t6809/bin:$PATH; O=$(realpath -m "$1"); shift || true; C=common09; [ -d $C ] || C=../common09; L=lz; [ -d $L ] || L=../../lz
T=$(mktemp -d); cp $C/* $L/* ./*.* $T/ 2>/dev/null || true; cd $T; gcc -O2 -w -o lz lz.c
python3 gen.py 256 160 32 96 1 > data.c; python3 tables.py data.c data.s
sed -i 's/ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT)/ch==EXPECT_H\&\&ck==EXPECT_L/' game.c
one() { gcc -E -P -I. "$@" $f.c -o $f.i; python3 widen.py $f.i ${f}_.c; cmoc --no-relocate -O2 -S ${f}_.c 2>&1 | grep -v "warning" || true; sed -i -E 's/^(\t(LD|ST|ADD|SUB|CMP|AND|OR|EOR|INC|DEC|CLR|TST|COM|NEG|LSL|LSR|ASR|ROL|ROR)[A-Z]*\t_[A-Za-z0-9_]+(\+[0-9]+)?),PCR/\1/; s/^\tLEAX\t(_[A-Za-z0-9_]+(\+[0-9]+)?),PCR/\tLDX\t#\1/' ${f}_.s; lwasm -f obj -o ${f}_.o ${f}_.s; }
[ -z "$DPAGE" ] || sed -i "s/[$]21\([0-3][0-9A-F]\)/\$$DPAGE\1/g; s/#[$]21$/#\$$DPAGE/" *.s
for f in game music plat; do one "$@" & done; wait
for f in sub sub2; do [ ! -f $f.s ] || lwasm -f raw -o $f.bin $f.s; done
for f in start copy draw6809 maths data; do lwasm -f obj -o $f.o $f.s; done
lwlink --format=decb --script=link.txt --map=g.map -o g.bin start.o game_.o music_.o plat_.o copy.o draw6809.o maths.o data.o
[ -z "$MAP" ] || cp g.map "$MAP"; python3 pack.py g.bin "$O"; cd /; rm -r $T
