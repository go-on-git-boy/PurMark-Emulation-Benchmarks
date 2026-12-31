# Build

`bash source/build.sh "Casio PV-1000 Benchmark.bin"` on Ubuntu 24.04 with sdcc 4.2 (only its assembler and linker), python3 and numpy gives exactly the game of the download.

The drawings are ready in `squares.pkl`. To make them again: prepare [tools](../../../tools/README.md), run `bash render/b.sh` in `consoles/sg1000/source`, which makes the drawing tool from the Dreamcast version, then `bash draw.sh` here (numpy, scipy and Pillow). On another processor they can come out a little differently, and then the check number changes.
