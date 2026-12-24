#!/bin/bash
# build.sh OUT.uze [-DPART=n] [-DTIME] : needs gcc-avr, avr-libc, python3
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); cp *.* $B/; cd $B
python3 gen.py tables.S names.h
avr-gcc -mmcu=atmega644 -std=gnu99 -O2 -fno-builtin -w "$@" video.S tables.S game.c -o rom.elf -Wl,-Map,map.txt; avr-size rom.elf; avr-objcopy -O binary rom.elf rom.bin; [ -z "$KEEP" ] || cp rom.elf $KEEP
python3 - "$O" <<'P'
import sys,struct,zlib
r=open('rom.bin','rb').read(); h=b'UZEBOX'+struct.pack('<BBIH',1,0,len(r),2026)+b'Uzebox Benchmark'.ljust(32,b'\0')+b'\0'*32+b'\0'*256+struct.pack('<I',zlib.crc32(r))+b'\0'+b'Four scenes that always play the same'.ljust(64,b'\0')
open(sys.argv[1],'wb').write(h.ljust(512,b'\0')+r)
P
cd /; rm -r $B
