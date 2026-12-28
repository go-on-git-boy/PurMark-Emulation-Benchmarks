# Build

`bash source/build.sh hs "HyperScan Benchmark.bin"` with python3, Pillow and a compiler for the console's processor: binutils 2.42 and gcc 4.9.4, both set up with `--target=score-elf`. gcc needs `--enable-languages=c --enable-obsolete --without-headers`, and only `make all-gcc`.
In `bfd/elf32-score7.c` of binutils the line `abs_value = value - rel_addr;` has to become `abs_value = value ^ rel_addr;`, or every jump backwards is refused on a 64-bit computer. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.
