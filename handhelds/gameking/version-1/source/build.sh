#!/bin/bash
# build.sh gk OUT.bin [-DPART=n] : needs llvm-mos (LLVM_MOS=its folder), python3, Pillow. BOOT=file.zip : our own start file too
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
C="${LLVM_MOS:?}/bin/clang --config $LLVM_MOS/bin/mos-common.cfg -mcpu=mos65c02 -nostartfiles -w"
$C -O2 -fno-lto "$@" -T gk.ld start.S tile.c -Wl,-Map=map -o game.bin
python3 -I - "$O" <<'P'
import sys
p=open('game.bin','rb').read(); assert len(p)==0xC000,len(p); open(sys.argv[1],'wb').write(p[:0x4000]+bytes(0x4000)+p[0x4000:])
P
[ -z "$BOOT" ] || { $C -c boot.S -o boot.o; "$LLVM_MOS/bin/ld.lld" --image-base=0 -Ttext=0x4000 -e boot boot.o -o boot.elf; "$LLVM_MOS/bin/llvm-objcopy" -O binary -j .text boot.elf boot.bin; python3 -I -c "import sys,zipfile; b=open('boot.bin','rb').read(); assert len(b)==0x4000,len(b); b=bytes(0x4000)+b+bytes(0x78000); z=zipfile.ZipFile(sys.argv[1],'w'); z.writestr(zipfile.ZipInfo('gm218.bin'),b); z.close()" "$BOOT"; }
