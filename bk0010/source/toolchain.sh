# builds a C compiler for the PDP-11 from Ubuntu's source packages (binutils-source, gcc-13-source), into ~/pdp/inst. Then: PDP=~/pdp/inst/bin bash build.sh
set -e
mkdir -p ~/pdp; cd ~/pdp; P=~/pdp/inst; export PATH=$P/bin:$PATH MAKEINFO=true
tar xf /usr/src/binutils/binutils-2.42.tar.xz; tar xf /usr/src/gcc-13/gcc-13.3.0.tar.xz
mkdir -p b1 b2
(cd b1; ../binutils-2.42/configure --target=pdp11-aout --prefix=$P --disable-nls --disable-werror --disable-gdb --disable-sim -q; make -s -j3; make -s install)
(cd b2; ../gcc-13.3.0/configure --target=pdp11-aout --prefix=$P --enable-languages=c --disable-nls --disable-libssp --disable-bootstrap --without-headers --disable-libquadmath --disable-shared --disable-threads -q; make -s -j3 all-gcc; make -s install-gcc; make -s -j3 all-target-libgcc; make -s install-target-libgcc)
echo ALLDONE
