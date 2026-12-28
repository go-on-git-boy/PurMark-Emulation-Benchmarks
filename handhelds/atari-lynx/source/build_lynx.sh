#!/bin/bash
# build.sh : builds the Atari Lynx game from src/ and data.bin. Needs llvm-mos (LLVM_MOS=its folder) and cc65
set -e; A=${1:+$(realpath -m "$1")}; cd "$(dirname "$0")"; OUT=${A:-$PWD/../Atari Lynx Benchmark.lnx}; L=${LLVM_MOS:?the folder of llvm-mos}; B=$(mktemp -d); cp ./* $B/; cd $B
"$L/bin/clang" --config "$L/bin/mos-common.cfg" -mcpu=mos65c02 -nostartfiles -Os -fno-lto -mllvm -disable-lsr -w $LYNXFLAGS -T link_lynx.ld start_lynx.s console_lynx.c -Wl,-Map=map -o game.bin
ca65 -t lynx boot_lynx.s -o boot.o; cp "$(cl65 --print-target-path)/../cfg/lynx.cfg" boot.cfg; sed -i 's/\$BE38 - __STACKSIZE__/$BE00/; s/\(__BANK0BLOCKSIZE__:.*value = \)\$0400/\1$0800/' boot.cfg; ld65 -C boot.cfg boot.o lynx.lib -o boot.lnx
python3 -I - "$OUT" <<'P'
import sys,re
b=open('boot.lnx','rb').read(); d=open('data.bin','rb').read(); h=bytearray(b[:64]); h[4:6]=(2048).to_bytes(2,'little'); h[10:42]=b"PURMARK".ljust(32,b"\0"); h[42:58]=b"FREEWARE".ljust(16,b"\0"); b=b[64:]
first=int(re.search(r'#define STREAM_BLOCK (\d+)',open('data.h').read())[1]); assert len(b)<=first*2048,('program too long',len(b))
r=b+bytes(first*2048-len(b))+d; assert len(r)<=524288,('cartridge too small',len(r)); open(sys.argv[1],'wb').write(h+r+bytes(524288-len(r))); print("program",len(b),"cartridge used",len(r))
P
python3 -I - <<'P'
import re
pool=int(re.search(r'^\s*([0-9a-f]+)\s.*pool = \.',open('map').read(),re.M)[1],16); size=int(re.search(r'POOL_SIZE (\d+)',open('data.h').read())[1])
assert pool+size<=0xBF80,('sprite memory does not fit',hex(pool),size); print('memory: program to',hex(pool),', sprites',size,'bytes, free',0xBF80-pool-size)
P
