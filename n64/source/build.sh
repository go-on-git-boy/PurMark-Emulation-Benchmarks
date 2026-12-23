#!/bin/bash
# build.sh [OUT.z64] [-DPART=n] : needs gcc-mips-linux-gnu, binutils-mips-linux-gnu and python3. PART=0 to 3 repeats one scene without end
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); O=$(realpath -m "${1:-../N64 Benchmark.z64}"); [ $# = 0 ] || shift; P=mips-linux-gnu-
${P}gcc -march=vr4300 -mfix4300 -mabi=32 -mno-abicalls -fno-pic -G0 -mhard-float -mfp32 -mno-odd-spreg -ffreestanding -fno-builtin -nostdlib -static -O2 -ffast-math -w "$@" -Wl,-T,n.ld -Wl,--build-id=none benchmark.c -o $T/s.elf -lgcc
${P}objcopy -O binary $T/s.elf $T/s.bin; S=$(( ($(stat -c %s $T/s.bin)+15)&~15 ))
${P}gcc -march=vr4300 -mabi=32 -mno-abicalls -fno-pic -DSIZE=$S -c boot.S -o $T/b.o; ${P}objcopy -O binary -j .text $T/b.o $T/b.bin
python3 - $T/b.bin $T/s.bin "$O" <<'P'
import sys,struct
b=open(sys.argv[1],'rb').read(); s=open(sys.argv[2],'rb').read()
h=struct.pack('>IIIIIIII',0x80371240,0xF,0x80000400,0x1444,0x42E6C405,0x7E570001,0,0)+b'N64 BENCHMARK'.ljust(20)+b'\0'*7+b'NEDE'+bytes([0x31])
r=(h+b).ljust(4096,b'\0')+s; r+=b'\0'*(-len(r)%(1<<20)); open(sys.argv[3],'wb').write(r)
P
cp $T/s.elf "${O%.z64}.elf"; mips-linux-gnu-size $T/s.elf
