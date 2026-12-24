#!/bin/bash
# build.sh gam OUT.bin [-DPART=n] : needs llvm-mos (LLVM_MOS=its folder), python3, Pillow. BOOT=file.zip : our own start file too
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
C="${LLVM_MOS:?}/bin/clang --config $LLVM_MOS/bin/mos-common.cfg -mcpu=mos6502 -nostartfiles -w"
$C -O2 -fno-lto -fno-unroll-loops -fno-inline-functions "$@" -T gam.ld start.S tile.c -Wl,-Map=map -o game.bin
python3 -I - "$O" <<'P'
import sys
p=open('game.bin','rb').read(); d=open('data.bin','rb').read(); assert len(p)==32768 and len(d)==1<<19,(len(p),len(d)); open(sys.argv[1],'wb').write(p+d[32768:])
P
[ -z "$BOOT" ] || { $C -c boot.S -o boot.o; "$LLVM_MOS/bin/ld.lld" --image-base=0 -Ttext=0xF000 -e boot boot.o -o boot.elf; "$LLVM_MOS/bin/llvm-objcopy" -O binary -j .text boot.elf boot.bin; python3 -I -c "import sys,zipfile; b=open('boot.bin','rb').read(); assert len(b)==4096,len(b); z=zipfile.ZipFile(sys.argv[1],'w'); [z.writestr(zipfile.ZipInfo(n),b) for n in ('gamate_bios_umc.bin','gamate_bios_bit.bin')]; z.close()" "$BOOT"; }
