#!/bin/bash
# build.sh [OUT.rpk] [-DPART=n] [-DTIME] : needs python3 and gcc 4.4.0 with the TMS9900 patch 1.19. Here it comes out of the Docker image cmcureau/tms9900-gcc, without network and with nothing but the sources
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../TI-99 4A Benchmark.rpk}"); shift || true; C=common; [ -d common ] || C=../common
T=$(mktemp -d); cp $C/* ./*.* $T/; cd $T; python3 gen.py crv tables.c 3579545 > gen.txt ; python3 port.py
cat > in.sh <<X
cd /work; P=tms9900-; F="${OPT:--Os -fno-inline} -Dsp=spn -std=gnu99 -fomit-frame-pointer -w -DCRV -DGCC4 $@"
for f in game lib tables; do \${P}gcc \$F -S \$f.c -o \$f.x || exit 1; awk -f mend.awk \$f.x > \$f.s; \${P}as \$f.s -o \$f.o || exit 1; done
\${P}as start.s -o start.o && \${P}as boot.s -o boot.o && \${P}ld -T ti.ld -Map map.txt start.o game.o lib.o tables.o \$(\${P}gcc -print-libgcc-file-name) -o p.elf && \${P}objcopy -O binary -j .text p.elf p.bin && \${P}ld -Ttext 0x6000 -e 0 boot.o -o b.elf && \${P}objcopy -O binary -j .text b.elf b.bin
X
docker run --rm --network none -v $T:/work cmcureau/tms9900-gcc sh /work/in.sh
grep -E "__end|__pad|__bss" map.txt; python3 pack.py p.bin b.bin "$O"; [ -n "$MAP" ] && cp map.txt "$MAP"; cd /; rm -rf "$T"
