#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs python3 and gcc 4.4.0 with the TMS9900 patch 1.19. Here it comes out of the Docker image cmcureau/tms9900-gcc, without network and with nothing but the sources
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Tomy Tutor Benchmark.bin}"); shift || true; C=common; [ -d common ] || C=../common
T=$(mktemp -d); cp $C/gen.py $C/common.py ./*.* $T/; cd $T; python3 gen.py crv tables.c 3579545 > gen.txt
cat > in.sh <<X
cd /work; P=tms9900-; F="-Os -fno-inline -Dsp=spn -std=gnu99 -fomit-frame-pointer -w $@"
for f in game tables; do \${P}gcc \$F -S \$f.c -o \$f.x || exit 1; awk -f mend.awk \$f.x > \$f.s; \${P}as \$f.s -o \$f.o || exit 1; done
\${P}as start.s -o start.o && \${P}ld -T tutor.ld -Map map.txt start.o game.o tables.o \$(\${P}gcc -print-libgcc-file-name) -o p.elf && \${P}objcopy -O binary -j .text p.elf p.bin
X
docker run --rm --network none -v $T:/work cmcureau/tms9900-gcc sh /work/in.sh
grep -E "__end|__pad" map.txt; python3 -I pack.py p.bin "$O"; [ -z "$MAP" ] || cp map.txt "$MAP"; [ -z "$ASM" ] || cp game.s "$ASM"; cd /; rm -rf "$T"
