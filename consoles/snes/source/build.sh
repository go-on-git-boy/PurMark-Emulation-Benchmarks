#!/bin/bash
# build.sh OUT.sfc [-DPART=n] : needs llvm-mos (LLVM_MOS=its folder), python3, python3-pil
: "${LLVM_MOS:?the folder of llvm-mos}"
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); shift; mkdir -p build; C="$LLVM_MOS/bin/clang --config $LLVM_MOS/bin/mos-common.cfg -nostartfiles -w"
python3 gen.py
$C -mcpu=mosspc700 -Os -fno-lto -S sound.c -o build/sound.s
sed -i -E 's/^\s*jmp\s+(\S+)/\t.byte 0x5f\n\t.short \1/' build/sound.s # the compiler writes this one jump with the number of another processor
# and it stores "number to memory" and "memory to memory" with their two parts the wrong way round
python3 - <<'P'
import re
s=open("build/sound.s").read(); n=lambda r: str(0x10+int(r))
s=re.sub(r"\bmov\s+__rc(\d+),#(\d+)",lambda m: ".byte 0x8f,%s,%s"%(m[2],n(m[1])),s)
s=re.sub(r"\bmov\s+__rc(\d+),__rc(\d+)",lambda m: ".byte 0xfa,%s,%s"%(n(m[2]),n(m[1])),s)
assert not re.search(r"mov\s+__rc\d+,[_#]",s); open("build/sound.s","w").write(s)
P
$C -mcpu=mosspc700 -nostdlib -fno-lto -T sound.ld sstart.s build/sound.s -o sound.bin
$C -mcpu=mosw65816 -O3 -fnonreentrant "$@" -T snes.ld start.s main.c -o build/game.bin
python3 rom.py build/game.bin assets.bin "$O"
