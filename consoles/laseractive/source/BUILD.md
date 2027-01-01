# Build

Prepare [tools](../../../tools/README.md) first: it makes the drawing tool from the Dreamcast version and puts the song in its place. Then, with [llvm-mos](https://github.com/llvm-mos/llvm-mos-sdk) (compiler 5421e27) in the folder `LLVM_MOS`,

`LLVM_MOS=... BOOT=pac-n10.bin bash source/build.sh "LaserActive Benchmark.mmi"`

on Ubuntu 24.04 with ffmpeg, python3, numpy, scipy and Pillow gives exactly the two files of the download. On another processor the film can come out a little differently.

`film.py` draws the film, prepares the song and writes the disc. `show.c` is the program: it keeps the player in step with the screen, runs the rules of the scenes and writes the result page.
