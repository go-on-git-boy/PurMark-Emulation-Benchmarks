#!/bin/bash
# build.sh OUTDIR [-DPART=n] : needs llvm-mos (LLVM_MOS=its folder), gcc, python3 with Pillow and numpy
set -e; O=$(realpath -m "$1"); shift; mkdir -p "$O"; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; cp *.* $B/; cd $B; N="TurboGrafx-CD Benchmark"
C="${LLVM_MOS:?}/bin/clang --config $LLVM_MOS/bin/mos-common.cfg -mcpu=moshuc6280 -nostartfiles -nostdlib -w -O2 -fno-lto"
if [ -z "$KEEP" ]; then gcc -O2 -w music.c -o music -lm; python3 sound.py ./music; python3 gen.py pce; python3 disc.py 1; fi
$C -T card.ld card.S -o card.bin; $C -T load.ld load.S -o load.bin
"$LLVM_MOS/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -mcpu=moshuc6280 -nostartfiles -w -O2 -fno-lto -fno-unroll-loops -fno-inline-functions "$@" -T pce.ld start.S tile.c -Wl,-Map=map -o game.bin
python3 disc.py 2 "$O/$N.cue"
python3 -c "import sys; c=open('card.bin','rb').read(); open(sys.argv[1],'wb').write(c+bytes(262144-len(c)))" "$O/gexpress.pce"
