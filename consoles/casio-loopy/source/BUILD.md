# Build

`bash source/build.sh FOLDER` on Ubuntu 24.04 with gcc-sh-elf (13.2) and python3 gives exactly the game files of the download.

`film.bin` holds the packed pictures and `data.h` the colors, words and notes. To make them again, prepare [tools](../../../tools/README.md) first, then run here (numpy, scipy, Pillow, a C++ compiler):

```sh
g++ -O3 -march=native -ffast-math -fopenmp -w pack_loopy.cpp -o pack
python3 pics_loopy.py        # the Dreamcast version's pictures in 255 colors a scene
bash pack_loopy.sh .         # the scenes, a few minutes
python3 make_loopy.py        # film.bin and data.h
```

On another processor the packed pictures can come out a little differently, and then the check number changes.
