#!/bin/bash
# build.sh OUT.j64 [-DPART=n -DPACE0=n ..] : needs gcc-m68k-linux-gnu, binutils-m68k-linux-gnu, python3 with numpy and Pillow
set -e
O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; cp ./* "$T"/; cd "$T"
python3 gen.py > models.log 2>&1 || { tail -20 models.log; exit 1; }
python3 jrisc.py gpu.s gpu.h gpu_code; python3 jrisc.py dsp.s dsp.h dsp_code
# the graphics processor's code must end below its table of corners (VBUF in gpu.s): nothing else would say so
python3 -c "import re,sys; e=int(re.search(r'X_END (\w+)',open('gpu.h').read())[1],16); v=int(re.search(r'^VBUF = (\w+)',open('gpu.s').read(),re.M)[1],16); sys.exit('gpu.s is %d bytes too long'%(e-v) if e>v else 0)"
m68k-linux-gnu-gcc -m68000 -malign-int -O3 -std=gnu11 -w -ffreestanding -fno-builtin -fno-tree-loop-distribute-patterns -nostdlib -fomit-frame-pointer -fno-pic -no-pie -Wl,--build-id=none -Wa,--noexecstack -T jag.ld boot.S main.c "$@" -o jag.elf
m68k-linux-gnu-objcopy -O binary -j .head -j .text -j .rodata -j .assets --pad-to=0xc00000 --gap-fill=0xff jag.elf "$O"
[ -n "$ELF" ] && cp jag.elf "$ELF"; m68k-linux-gnu-size jag.elf
