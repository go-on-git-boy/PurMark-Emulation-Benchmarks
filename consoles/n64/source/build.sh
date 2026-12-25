#!/bin/bash
# build.sh [OUT.z64] [-DPART=n] : needs gcc-mips-linux-gnu, binutils-mips-linux-gnu, gcc, ffmpeg, python3. PART=0 to 3 repeats one scene without end. ART=folder keeps the calculated pictures, models and music there for the next build
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-PurMark Nintendo 64.z64}"); mkdir -p "$(dirname "$O")"; [ $# = 0 ] || shift; T=$(mktemp -d); A=${ART:-$T/art}; mkdir -p "$A"; A=$(cd "$A"; pwd); P=mips-linux-gnu-
[ -e "$A/data.h" ] && [ "$A/data.h" -nt convert.c ] || { gcc -O2 -w -ffp-contract=off -I. convert.c -o "$T/convert" -lm; "$T/convert" > "$T/data.h" 2> "$A/art.log"; mv "$T/data.h" "$A/data.h"; }
[ -e "$A/music" ] || { gcc -O3 -w pack.c -o "$T/pack" -lm; ffmpeg -v error -nostdin -y -i music.wav -af aresample=38400:resampler=swr:filter_size=64 -f s16le -ac 2 "$T/m.s16"; "$T/pack" music "$T/m.s16" "$A/music" 2>> "$A/art.log"; }
${P}gcc -I. -I"$A" -march=vr4300 -mfix4300 -mabi=32 -mno-abicalls -fno-pic -G0 -mhard-float -mfp32 -mno-odd-spreg -ffreestanding -fno-builtin -nostdlib -static -O3 -ffast-math -fwrapv -w "$@" -Wl,-T,n.ld -Wl,--build-id=none main.c -o "$T/s.elf" -lgcc
cd "$T"; ${P}objcopy -O binary s.elf s.bin; B=$((0x$(${P}nm s.elf | grep ' _bss$' | cut -d' ' -f1) & 0x1fffffff)); S=$(( (B-0x400+15)&~15 )); E=$((0x$(${P}nm s.elf | grep ' _end$' | cut -d' ' -f1) & 0x1fffffff)); echo "program $S bytes, memory up to $E of 4194304"; [ $E -lt 4128768 ] || { echo "too big"; exit 1; }
${P}gcc -march=vr4300 -mabi=32 -mno-abicalls -fno-pic -DSIZE=$S -c "$OLDPWD/boot.S" -o b.o; ${P}objcopy -O binary -j .text b.o b.bin
python3 - b.bin s.bin "$A/music" $S "$O" <<'P'
import sys,struct
b,s,m=(open(f,'rb').read() for f in sys.argv[1:4]); S=int(sys.argv[4])
h=struct.pack('>IIIIIIII',0x80371240,0xF,0x80000400,0x1444,0x42E6C405,0x7E570005,0,0)+b'PURMARK N64'.ljust(20)+b'\0'*7+b'NEDE'+bytes([0x31])
r=(h+b).ljust(4096,b'\0')+s.ljust(S,b'\0')+m; r+=b'\0'*(-len(r)%(1<<20)); open(sys.argv[5],'wb').write(r)
P
cp s.elf "${O%.z64}.elf"; ls -l "$O"; rm -r "$T"
