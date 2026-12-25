#!/bin/bash
# build.sh OUT [-DPART=n, -DTIME] : needs gcc-arm-none-eabi and python3
set -e; OUT=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; X=; [ -f expect.h ] && X="-include expect.h"; B=$(mktemp -d); P=arm-none-eabi-; A="-marm -mbig-endian -mcpu=strongarm110 -mfloat-abi=soft"
for f in main lib; do ${P}gcc $A -O2 -include longmul.h -ffreestanding -fno-strict-aliasing -fno-common -fno-builtin -Wall -Wno-unused -Wno-misleading-indentation -Wno-missing-braces $X "$@" -S $f.c -o $B/$f.s; python3 halfword.py $B/$f.s $B/$f.x.s; done
${P}gcc $A -nostdlib -Wl,--no-warn-mismatch -T link.ld start.s $B/main.x.s $B/lib.x.s -o $B/a.elf
if ${P}objdump -d $B/a.elf | grep -E "\s[us]m(ull|lal)|(ldr|str)[a-z]*(h|sb)[a-z]*\s[^;]*(\], [a-z]|, -?[a-z][a-z0-9]*\])"; then echo "a command the emulator does not know is left"; exit 1; fi
${P}objcopy -O binary $B/a.elf $B/a.bin; python3 -c "import sys; b=open(sys.argv[1],'rb').read(); print(len(b),'bytes'); open(sys.argv[2],'wb').write(b+bytes(0x800000-len(b)))" $B/a.bin "$OUT"
