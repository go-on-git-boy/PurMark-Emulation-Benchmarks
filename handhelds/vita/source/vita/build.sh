#!/bin/bash
# build.sh OUT.vpk [-DPART=n, -DTIME] : needs vitasdk (vitasdk/vitasdk on Docker Hub); starts that container by itself when Docker is there
cd "$(dirname "$0")"; OUT=$(realpath -m "$1"); shift; if [ -z "$VITASDK" ]; then T=out$$.vpk; docker run --rm -e VITASDK=/usr/local/vitasdk -v "$(cd ..; pwd)":/src -w /src/vita vitasdk/vitasdk bash build.sh $T "$@" && python3 zip.py $T "$OUT" && rm $T; exit; fi
set -e; PATH=$VITASDK/bin:$PATH; B=$(mktemp -d); X=; [ -f expect.h ] && X="-include expect.h"
arm-vita-eabi-gcc -Wl,-q -O2 -ffast-math -ffunction-sections -Wl,--gc-sections -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces $X "$@" main.c -o $B/a.elf -lvita2d -lSceDisplay_stub -lSceGxm_stub -lSceSysmodule_stub -lSceCtrl_stub -lScePgf_stub -lScePvf_stub -lSceCommonDialog_stub -lSceAppMgr_stub -lSceAudio_stub -lScePower_stub -lfreetype -lpng -ljpeg -lz -lbz2 -lm
vita-elf-create $B/a.elf $B/a.velf >/dev/null; vita-make-fself -c -s $B/a.velf $B/eboot.bin; vita-mksfoex -s TITLE_ID=BNCH00001 "PS Vita Benchmark" $B/param.sfo; vita-pack-vpk -s $B/param.sfo -b $B/eboot.bin "$OUT" # zip.py then takes the date of today out, so that every build gives the same file
