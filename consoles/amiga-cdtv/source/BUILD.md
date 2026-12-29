# Build

`bash source/build.sh "Amiga CDTV Benchmark.cue"` on Ubuntu 24.04 with gcc-m68k-linux-gnu, genisoimage, python3. It makes the `.cue`, the `.iso` and our own start file `kick34005.A500`, exactly the files of the download.

`film.bin` holds the prepared pictures and the song. `pack_cdtv.c` is the program that packed the pictures, `codes_cdtv.py` made its list of codes and `unpack_cdtv.s`.
