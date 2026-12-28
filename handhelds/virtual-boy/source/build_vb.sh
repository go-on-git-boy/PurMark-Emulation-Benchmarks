#!/bin/bash
# build_vb.sh OUT.vb [-DPART=n] : needs v810-gcc (4.9.4 with John Brandwood's patches, github.com/jbrandwood/v810-gcc, commit 7d37f0e) in the PATH or in V810=folder of its programs, and python3. Runs in the folder that make.py wrote
set -e; O=$1; shift; T=$(mktemp -d); P=${V810:+$V810/}v810-
python3 -I build_vb.py volume volume.bin
F="-mv810 -O2 -std=gnu99 -ffreestanding -fno-builtin -fno-strict-aliasing -msda=0 -mzda=0 -w"
${P}gcc $F -DSPACED '-DSPEED_N="4162"' '-DCONSOLE_C="console_vb.c"' "$@" $DEF -c show.c -o $T/show.o; ${P}as start_vb.s -o $T/start.o
${P}ld -T link_vb.ld $T/start.o $T/show.o $(${P}gcc -mv810 -print-libgcc-file-name) -o $T/game.elf
${P}objcopy -O binary -R .vec $T/game.elf $T/game.bin; ${P}objcopy -O binary -j .vec $T/game.elf $T/vec.bin
python3 -I build_vb.py rom $T/game.bin $T/vec.bin "$O"; rm -r $T volume.bin
