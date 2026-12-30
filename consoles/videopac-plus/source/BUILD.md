# Build

`bash source/build.sh "Videopac+ G7400 Benchmark.bin"` with python3 and numpy gives exactly the game of the download, and `own-g7400.bin` beside it. The assembler is our own.

The drawings are ready in the files `.cells` and `t0.txt` to `t5.txt`. To make them again: prepare [tools](../../../tools/README.md), run `bash render/b.sh` in `consoles/sg1000/source`, which makes the drawing tool from the Dreamcast version, then `bash draw.sh vpp_cset.c` here (numpy, scipy, Pillow, a C++ compiler). `vpp_cset.c` is a file of O2EM's source with the shapes of the console's built-in signs. On another processor the drawings can come out a little differently, and then the check number changes.
