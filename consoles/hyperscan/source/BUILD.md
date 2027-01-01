# Build

`bash source/build.sh "HyperScan Benchmark.bin"` with python3 and a compiler for the console's processor gives exactly the file of the download. The compiler: binutils 2.42 and gcc 4.9.4, both set up with `--target=score-elf`. gcc needs `--enable-languages=c --enable-obsolete --without-headers`, and only `make all-gcc`. In `bfd/elf32-score7.c` of binutils every line `abs_value = value - rel_addr;` has to become `abs_value = value ^ rel_addr;`, or every jump backwards is refused on a 64-bit computer.

`data.bin` holds the packed pictures and the song, `data.h` the tables and letters. To make them again, prepare [tools](../../../tools/README.md) first, then run here (numpy, scipy, Pillow, ffmpeg, a C++ compiler):

```sh
g++ -O3 -march=native -fopenmp -o pack pack_hs.cpp
python3 pics_hs.py              # the Dreamcast version's pictures in 1024 colors a scene
bash pack_hs.sh .               # the scenes, about ten minutes
python3 make_hs.py              # data.bin and data.h
```

On another processor the packed pictures can come out a little differently, and then the check number changes.
