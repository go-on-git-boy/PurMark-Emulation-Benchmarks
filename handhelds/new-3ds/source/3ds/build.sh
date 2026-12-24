#!/bin/bash
# build.sh OUT.3dsx [-DNEW3DS, -DPART=n, -DTIME] : needs devkitARM with libctru and citro3d (devkitpro/devkitarm on Docker Hub); starts that container by itself when Docker is there
cd "$(dirname "$0")"; OUT=$(realpath -m "$1"); shift; if [ -z "$DEVKITPRO" ]; then T=out$$.3dsx; docker run --rm -v "$(cd ..; pwd)":/src -w /src/3ds devkitpro/devkitarm bash build.sh $T "$@" && mv $T "$OUT"; exit; fi
set -e; D=$DEVKITPRO; B=$(mktemp -d); PATH=$D/devkitARM/bin:$D/tools/bin:$PATH; A="-march=armv6k -mtune=mpcore -mfloat-abi=hard -mtp=soft"; N="3DS Benchmark"; [[ " $* " == *NEW3DS* ]] && N="New 3DS Benchmark"
X=; [ -f expect.h ] && X="-include expect.h"; picasso -o $B/v.shbin v.pica; bin2s -a 4 -H $B/v_shbin.h $B/v.shbin | arm-none-eabi-as -o $B/v.o -
arm-none-eabi-gcc -O2 -mword-relocations -ffunction-sections -Wall -Wno-unused -Wno-misleading-indentation $A -D__3DS__ $X "$@" -I$B -I$D/libctru/include -c main.c -o $B/m.o
arm-none-eabi-gcc -specs=3dsx.specs $A -Wl,--gc-sections $B/m.o $B/v.o -L$D/libctru/lib -lcitro3d -lctru -lm -o $B/a.elf
python3 icon.py $B/icon.png; smdhtool --create "$N" "Plays by itself" "Free, not for sale" $B/icon.png $B/a.smdh; 3dsxtool $B/a.elf "$OUT" --smdh=$B/a.smdh
