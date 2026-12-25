#!/bin/bash
# build.sh OUT.zip : needs Docker (compiler: devkitARM) and python3. DEF="-DP_EXPECT=0x..." changes numbers, KEEP=folder keeps the parts
set -e
here=$(cd "$(dirname "$0")" && pwd); out=$(realpath "$1"); t=${KEEP:-$(mktemp -d)}; mkdir -p "$t"; cp "$here"/* "$t"/; cd "$t"
python3 gen.py >data.h; python3 letters.py >font.h
docker run --rm -v "$t":/w -w /w devkitpro/devkitarm sh -c "PATH=/opt/devkitpro/devkitARM/bin:\$PATH; arm-none-eabi-gcc -std=gnu99 -O2 -marm -march=armv6 -mtune=arm1136j-s -mfloat-abi=soft -ffast-math -fno-math-errno -fno-common -fno-short-enums -fno-strict-aliasing $DEF -w -nostartfiles -Wl,--no-warnings,-q,-T,link.x,--build-id=none start.s main.c -o game.elf -Wl,-Map=game.map -lm -lc -lgcc && arm-none-eabi-objcopy -O binary game.elf game.bin && arm-none-eabi-size game.elf"
python3 pack.py game.elf game.bin 109001 "$out"; ls -l "$out"
