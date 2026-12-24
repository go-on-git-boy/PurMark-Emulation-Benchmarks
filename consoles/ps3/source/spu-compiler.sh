#!/bin/bash
# spu-compiler.sh : makes the compiler for the small processors in /opt/spu, from the packages binutils-source (2.42) and gcc-9-source of Ubuntu 24.04.
# Also needs build-essential, flex, bison and libgmp-dev, libmpfr-dev, libmpc-dev. Takes about ten minutes.
set -e; W=$(mktemp -d); cd $W; tar xf /usr/src/binutils/binutils-2.42.tar.xz; tar xf /usr/src/gcc-9/gcc-9.5.0.tar.xz; export PATH=/opt/spu/bin:$PATH; mkdir b g
cd b; ../binutils-2.42/configure --target=spu-elf --prefix=/opt/spu --disable-nls --disable-gdb --disable-werror --disable-gprofng; make -j$(nproc) MAKEINFO=true; make install MAKEINFO=true
cd ../g; ../gcc-9.5.0/configure --target=spu-elf --prefix=/opt/spu --enable-obsolete --enable-languages=c --disable-nls --disable-libssp --disable-shared --disable-threads --without-headers --disable-bootstrap --with-newlib --disable-multilib; make -j$(nproc) all-gcc MAKEINFO=true; make install-gcc MAKEINFO=true; rm -rf $W
