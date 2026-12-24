#!/bin/bash
# mk.sh : builds start/mcpx.bin (512 bytes) and start/flash.bin (256 KB). Needs clang, lld and nxdk (NXDK_DIR) for the names of the services
set -e; export NXDK_DIR=${NXDK_DIR:-/nxdk}; P=$NXDK_DIR/bin; export PATH=$P:$PATH; T=${T:-/tmp/xbstart}; mkdir -p $T out
clang -target i386-pc-win32 -c boot.s -o $T/boot.o; clang -target i386-pc-win32 -march=pentium3 -c entry.s -o $T/entry.o
$P/nxdk-cc -O2 -mno-sse -mno-mmx -msoft-float -fno-stack-protector -fno-pic -mno-stack-arg-probe -fms-extensions -Wall -Wno-unused-function -Wno-misleading-indentation -Wno-parentheses -Wno-unused-variable -c kernel.c -o $T/kernel.o
lld -flavor link -machine:x86 -subsystem:native -fixed -base:0x80010000 -entry:kmain -nodefaultlib -safeseh:no -align:16 -merge:.start=.text -out:$T/k.exe $T/entry.o $T/kernel.o -map:$T/k.map 2>&1 | grep -v 'align specified' || true
python3 -I flat.py $T/k.exe $T/boot.o out
