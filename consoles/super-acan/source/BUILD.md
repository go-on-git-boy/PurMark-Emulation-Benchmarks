# Build

`BOOT=supracan.zip bash source/build.sh "Super Acan Benchmark.bin"` on Ubuntu 24.04 with gcc-m68k-linux-gnu (13.2) and python3 gives exactly the two files of the download.

`film.bin` holds the packed pictures and the song, `data.h` the colors, words and the little program of the sound processor. To make them again, prepare [tools](../../../tools/README.md) first, then run here (numpy, scipy, Pillow, ffmpeg, a C++ compiler):

```sh
g++ -O3 -march=native -fopenmp -w pack_acan.cpp -o pack
python3 pics_acan.py         # the Dreamcast version's pictures in 255 colors a scene
bash pack_acan.sh .          # the scenes, a few minutes
python3 make_acan.py         # film.bin and data.h
```

On another processor the packed pictures can come out a little differently, and then the check number changes.
