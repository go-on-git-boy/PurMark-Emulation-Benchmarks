#!/bin/bash
# build.sh [OUT.iso] [-DPART=n] : needs gcc-mipsel-linux-gnu, binutils-mipsel-linux-gnu and python3. PART=0 to 3 repeats one scene without end
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); O=$(realpath -m "${1:-../PSP Benchmark.iso}"); [ $# = 0 ] || shift
mipsel-linux-gnu-gcc -march=mips2 -mno-check-zero-division -mabi=eabi -mgp32 -mlong32 -msingle-float -mfp32 -mno-abicalls -fno-pic -G0 -O2 -ffast-math \
  -fno-builtin -ffreestanding -fno-toplevel-reorder -nostdlib -static -Wl,--build-id=none -Wl,-z,max-page-size=0x1000 -w -Wa,--no-warn "$@" -T n.ld benchmark.c -o "$T/benchmark.elf"
# the system finds the program's description through the address field of the first segment
python3 - "$T/benchmark.elf" <<'P'
import struct,sys
b=bytearray(open(sys.argv[1],'rb').read()); ph=struct.unpack_from('<I',b,28)[0]; i=b.find(b'\0\0\1\1PSP Benchmark'); struct.pack_into('<I',b,ph+12,i); open(sys.argv[1],'wb').write(b)
P
python3 iso.py "$T/benchmark.elf" "$O" "PSP Benchmark" BNCH00001
rm -r "$T"
