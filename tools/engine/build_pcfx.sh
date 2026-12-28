#!/bin/bash
# build_pcfx.sh OUT.cue : needs v810-gcc (4.9.4 with John Brandwood's patches, github.com/jbrandwood/v810-gcc, commit 7d37f0e) in the PATH or in V810=folder of its programs, and python3. Runs in the folder that make.py wrote
set -e; T=$(mktemp -d); P=${V810:+$V810/}v810-
F="-mv810 -O2 -fno-builtin -fno-strict-aliasing -msda=0 -w"
${P}gcc $F $DEF -DFAST_TILES -DFAST_MAP '-DCONSOLE_C="console_pcfx.c"' -c show.c -o $T/show.o; ${P}as start_pcfx.s -o $T/start.o
${P}ld -T link_pcfx.ld $T/start.o $T/show.o $(${P}gcc -mv810 -print-libgcc-file-name) -o $T/game.elf; ${P}objcopy -O binary $T/game.elf $T/game.bin
python3 -I build_pcfx.py $T/game.bin "$1" "$P"; rm -r $T
