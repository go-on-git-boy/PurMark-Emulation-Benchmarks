#!/bin/bash
# build.sh OUT [-D..] : builds the PlayStation 4 Benchmark from the files here into OUT (an eboot.bin).
# Needs clang, lld and llvm 18 (Ubuntu 24.04: packages clang, lld, llvm, libclang-common-18-dev) and python3. Nothing of Sony's is used.
# -DPART=0 to 3 repeats one scene without an end, for measuring.
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); shift; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
cp chip.cl gcn.h gcn.ll chips.py pack.py "$T"/; (cd "$T" && python3 chips.py . && python3 pack.py stubs imp.s)
F="--target=x86_64-unknown-freebsd -march=btver2 -Wno-unused-command-line-argument"
clang $F -O2 -ffp-contract=off -fno-strict-aliasing -fwrapv -fsigned-char -ffreestanding -fPIE -fno-stack-protector -fno-asynchronous-unwind-tables -fvisibility=hidden -w -I"$T" "$@" -c main.c -o "$T/main.o"
clang $F -c start.s -o "$T/start.o"; clang $F -c "$T/imp.s" -o "$T/imp.o"
ld.lld -pie -T link.ld -z max-page-size=0x4000 -z norelro --no-dynamic-linker -o "$T/a.elf" "$T/main.o" "$T/start.o" "$T/imp.o"
python3 pack.py pack "$T/a.elf" "$O"
