#!/bin/bash
# build.sh [flags] : makes "../PS5 Benchmark/eboot.bin".
# Needs clang, lld and llvm 18.1.3 (Ubuntu 24.04: packages clang, lld, llvm, libclang-common-18-dev) and python3.
# Flag for measuring: -DPART=0 to 3 repeats one scene without an end.
set -e; cd "$(dirname "$0")"; W=$(mktemp -d); mkdir -p "../PS5 Benchmark"; OUT=$(cd "../PS5 Benchmark"; pwd); cp *.c *.h *.s *.ld *.py *.cl *.ll $W/; cd $W; mkdir o
python3 chips.py o; python3 pack.py stubs o/imp.s; F="--target=x86_64-unknown-freebsd -march=znver2 -Wno-unused-command-line-argument"
clang $F -O2 -ffast-math -fno-finite-math-only -ffreestanding -fPIE -fno-stack-protector -fno-asynchronous-unwind-tables -fvisibility=hidden -w -Werror=implicit-function-declaration -Io "$@" -c main.c -o o/main.o
clang $F -c start.s -o o/start.o; clang $F -c o/imp.s -o o/imp.o
ld.lld -pie -T link.ld -z max-page-size=0x4000 -z norelro --no-dynamic-linker -o o/a.elf o/main.o o/start.o o/imp.o
python3 pack.py pack o/a.elf "$OUT/eboot.bin"; cd /; rm -rf $W; sha256sum "$OUT/eboot.bin"
