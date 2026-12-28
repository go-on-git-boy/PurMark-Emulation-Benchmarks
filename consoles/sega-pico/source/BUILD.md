# Build

`FAST=1 bash source/build.sh "Sega Pico Benchmark.bin"` on Ubuntu 24.04 with `gcc-m68k-linux-gnu` (13) and `python3`. This gives exactly the game in the zip.
Without `FAST=1` it draws all pictures and the sound anew (also needs `gcc`, `python3-numpy` and `python3-pil`).
