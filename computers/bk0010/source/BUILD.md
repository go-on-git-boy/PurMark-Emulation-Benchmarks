# Build

`PDP=/path/to/pdp11/bin bash source/build.sh "BK-0010 Benchmark.bin"` on Ubuntu 24.04 with python3, Pillow, and binutils 2.42 and gcc 13.3.0 for the pdp11
(`source/toolchain.sh` builds both from Ubuntu's source packages). Another version of the tools can give a slightly different file.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.
