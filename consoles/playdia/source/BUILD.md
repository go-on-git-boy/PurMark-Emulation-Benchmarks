# Build

Prepare [tools](../../../tools/README.md) first: it makes the drawing tool from the Dreamcast version and puts the song in its place. Then `bash source/build.sh "Playdia Benchmark.cue"` on Ubuntu 24.04 with gcc 13, ffmpeg, python3, numpy, scipy and Pillow gives exactly the files of the download. On another processor the film can come out a little differently.

`film.py` draws the film and prepares the sound, `disc.c` packs both into the console's own format.
