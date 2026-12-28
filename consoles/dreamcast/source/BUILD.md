# Build

`bash source/build.sh` on Ubuntu 24.04 with the packages `gcc-sh4-linux-gnu` (13.3.0), `binutils-sh4-linux-gnu`, `gcc-arm-none-eabi` (13.2.1) and `python3`.
This makes the folder `Dreamcast Benchmark` with exactly the game files of the download.
`bash source/build.sh "../Scene 2" -DPART=2` repeats one scene (0 to 3) without an end, for measuring. `-DCOUNT` shows corners and triangles.
To make it harder, change only `source/load.h`.
