# Build

`bash source/build.sh "PocketStation Benchmark.mcr"` on Ubuntu 24.04 with python3, numpy, gcc and gcc-arm-none-eabi (13.2). It reads the show from `tools/show` of this repository and gives exactly the two files in the download (the card and `pocketstation.bin`).

- `art.py`: every picture, drawn for 32 by 32 points, and where the figures are in every picture.
- `game.c`: puts the pictures together, plays the sound, makes the check number. `build.py` also compiles it for the computer it runs on: that gives the check number the console has to reach.
- `SHOW=folder` also writes those pictures (`shown.raw`, a byte a point); an emulator has to show the same ones.
- `NOMUSIC=1` builds the farts alone, to measure their loudness.

The program links GCC's own division routine (libgcc, with its runtime exception), no other library.
