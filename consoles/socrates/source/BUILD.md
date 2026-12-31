# Build

`BOOT=socrates.zip bash source/build.sh "Socrates Benchmark.bin"` on Ubuntu 24.04 with gcc 13, sdcc 4.2, python3, numpy, scipy and Pillow gives exactly the files in the download. It uses the letters in [tools](../../../tools/README.md), which has to be there. On another processor the pictures can be packed a little differently, and then the check number changes.

The drawings are ready in the files `q0.npz` to `q3.npz`, `qt.npz` and `qr.npz`. To make them again: prepare [tools](../../../tools/README.md), run `bash render/b.sh` in `consoles/sg1000/source`, which makes the drawing tool from the Dreamcast version, then `bash draw.sh` here.

`quant.py` turns the scenes into the console's colors, `enc.cpp` packs the changes from picture to picture, `hot.s` and `main.c` are the program.
