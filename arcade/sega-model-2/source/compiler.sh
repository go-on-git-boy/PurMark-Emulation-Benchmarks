#!/bin/bash
# compiler.sh [WHERE] : makes a compiler for the i960 in WHERE (default ~/i960) out of binutils 2.25 and GCC 3.4.6, the last ones that knew it. Needs curl, gcc, make, bison, flex, texinfo and about 5 minutes. Nothing of it goes into the game
set -e
W=${1:-$HOME/i960}; mkdir -p "$W"; W=$(cd "$W"; pwd); T=$(mktemp -d); cd "$T"; P=https://old-releases.ubuntu.com/ubuntu/pool
get() { for u in "$@"; do curl -fsSL "$u" -o "${u##*/}" && return; done; return 1; }
get $P/main/b/binutils/binutils_2.25.orig.tar.gz $P/main/b/binutils-arm64-cross/binutils_2.25.orig.tar.gz; get $P/universe/g/gcc-3.4/gcc-3.4_3.4.6.orig.tar.gz $P/main/g/gcc-3.4/gcc-3.4_3.4.6.orig.tar.gz
tar xzf binutils_2.25.orig.tar.gz; tar xzf gcc-3.4_3.4.6.orig.tar.gz; tar xjf "$(find . -name 'gcc-3.4.6.tar.bz2')"
mkdir b1; cd b1; ../binutils-2.25/configure --target=i960-elf --prefix="$W" --disable-nls --disable-werror --disable-gdb --enable-obsolete --disable-gold > log 2>&1; make -j4 MAKEINFO=true >> log 2>&1; make install MAKEINFO=true >> log 2>&1; cd ..
cat > gcc-3.4.6/libiberty/strerror.c <<'C'
/* in place of the old one, which doesn't fit today's C library */
#include "ansidecl.h"
#include "libiberty.h"
int errno_max(void) { return 133; } const char* strerrno(int e) { return "errno"; } int strtoerrno(const char* n) { return 0; }
C
C="-O1 -std=gnu89 -w -U_FORTIFY_SOURCE"; mkdir "$W/gccbuild"; cd "$W/gccbuild"; PATH="$W/bin:$PATH" CFLAGS="$C" "$T/gcc-3.4.6/configure" --build=x86_64-unknown-linux-gnu --host=x86_64-unknown-linux-gnu --target=i960-elf --prefix="$W" --enable-languages=c --disable-nls --disable-threads --disable-shared --without-headers --with-newlib --enable-obsolete --disable-libssp > log 2>&1
PATH="$W/bin:$PATH" make CFLAGS="$C" MAKEINFO=true all-gcc >> log 2>&1 || true # its library for numbers without a calculator can't be built, nor is it needed
ln -sfn gccbuild/gcc "$W/gcc"; "$W/gcc/xgcc" --version | head -1; "$W/bin/i960-elf-as" --version | head -1; rm -r "$T"
