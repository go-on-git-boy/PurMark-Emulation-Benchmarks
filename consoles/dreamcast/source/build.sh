#!/bin/bash
# build.sh [FOLDER] [-DPART=n] : needs gcc-sh4-linux-gnu, binutils-sh4-linux-gnu, gcc-arm-none-eabi and python3. PART=0 to 3 repeats one scene without end.
# build.sh FOLDER naomi|atomiswave : the same game for the arcade boards with these chips
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); O=$(realpath -m "${1:-../Dreamcast Benchmark}"); [ $# = 0 ] || shift; BOARD=; case "$1" in naomi|atomiswave) BOARD=$1; shift; set -- "-DBOARD=\"${BOARD^^}\"" "$@";;
 naomi2) BOARD=$1; shift; set -- "-DBOARD=\"NAOMI 2\"" -DELAN "$@";; esac
arm-none-eabi-gcc -marm -march=armv4 -O2 -ffreestanding -fno-builtin -nostdlib -static -w -Wl,-T,a.ld -Wl,--build-id=none sound7.c -o "$T/s7.elf" -lgcc; arm-none-eabi-objcopy -O binary "$T/s7.elf" "$T/s7.bin"
python3 -c "import sys,struct; d=open(sys.argv[1],'rb').read(); d+=bytes(-len(d)%4); print('static const unsigned prog7[]={'+','.join(hex(x[0]) for x in struct.iter_unpack('<I',d))+'};')" "$T/s7.bin" > "$T/sound7.h"
# The compiler can only be told that functions start in double precision. The game uses single precision and its 4x4 instructions only,
# so the changes of precision are taken out of the assembler text; a leftover double would stop the build here
sh4-linux-gnu-gcc -I"$T" -ml -m4 -O2 -ffreestanding -fno-pic -fno-builtin -ffast-math -fstack-reuse=none -ffp-contract=off -fsingle-precision-constant -w "$@" -S benchmark.c -o "$T/benchmark.s"
sed -i -E 's/^\tlds(\.l)?\t(@?r[0-9]+\+?),fpscr$/\tnop/' "$T/benchmark.s"
if grep -nP '^\t(f[a-z]+\t.*\bdr[0-9]|fcnv|fschg|lds.*fpscr)' "$T/benchmark.s"; then echo "double precision left"; exit 1; fi
A=0x8C010000; [ -z "$BOARD" ] || A=0x8C021000; sed "s/0x8C010000/$A/" l.ld > "$T/l.ld"
sh4-linux-gnu-gcc -ml -m4 -nostdlib -static -no-pie -Wl,-T,"$T/l.ld" -Wl,--build-id=none -Wl,--no-warn-rwx-segments "$T/benchmark.s" -o "$T/benchmark.elf" -lgcc
sh4-linux-gnu-objcopy -O binary "$T/benchmark.elf" "$T/benchmark.bin"
if [ -z "$BOARD" ]; then python3 disc.py "$O" "$T/benchmark.bin" 1/1
else mkdir -p "$O"; echo 'ENTRY(_start) SECTIONS { . = 0xA0000000; .text : { *(.text.start) *(.text*) *(.rodata*) } /DISCARD/ : { *(.note*) *(.comment*) *(.eh_frame*) *(.gnu*) } }' > "$T/b.ld"
	sh4-linux-gnu-gcc -ml -m4 -Os -ffreestanding -nostdlib -static -fno-pic -no-pie -fno-builtin -w -D${BOARD^^} -Wl,-T,"$T/b.ld" -Wl,--build-id=none -Wl,--no-warn-rwx-segments arcade/boot.S arcade/boot.c -o "$T/b.elf" -lgcc; sh4-linux-gnu-objcopy -O binary "$T/b.elf" "$T/b.bin"
	python3 arcade/pack.py $BOARD "$T/b.bin" "$T/benchmark.bin" "$O"; fi
rm -r "$T"
