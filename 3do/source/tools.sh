#!/bin/bash
# tools.sh FOLDER : fetches a compiler that still knows the ARM6 (GCC 6.3.1 and binutils 2.27 from Ubuntu 18.04, the library isl 0.17.1 from conda-forge) into FOLDER; nothing is installed
set -e; mkdir -p "$1"; D=$(realpath "$1"); cd "$D"; U=http://archive.ubuntu.com/ubuntu/pool/universe
get() { [ -s "$1" ] || curl -sSfL -o "$1" "$2"; echo "$3  $1" | sha256sum -c --quiet; }
get gcc.deb "$U/g/gcc-arm-none-eabi/gcc-arm-none-eabi_6.3.1+svn253039-1build1_amd64.deb" ff0af32a53aa8023eb7a5df6e7b2dfa8b24ea6e338a669dfbdeb92ffade3c15f
get binutils.deb "$U/b/binutils-arm-none-eabi/binutils-arm-none-eabi_2.27-9ubuntu1+9_amd64.deb" 952852d5b49de55cae1548c7428a1c8ddc92f359d171b851e8c494f76b7d2c7f
get isl.tar.bz2 https://conda.anaconda.org/conda-forge/linux-64/isl-0.17.1-0.tar.bz2 1300f91f1f40b1b08a6a16f3273dcffddf63fa1a72043c7db426ff758aadcf26
dpkg -x gcc.deb .; dpkg -x binutils.deb .; mkdir -p isl; tar xjf isl.tar.bz2 -C isl; cp isl/lib/libisl.so.15 usr/lib/
