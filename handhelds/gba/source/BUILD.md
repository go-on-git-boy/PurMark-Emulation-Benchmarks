# Build

`bash source/build.sh "GBA Benchmark.gba"` on Ubuntu 24.04 with the packages `gcc`, `gcc-arm-none-eabi` (13.2.1), `python3`, `python3-pil`, `python3-numpy` and `ffmpeg`, in about 2.5 minutes.
This gives exactly the file above, in the folder `source`. It draws all figures with the program of the Dreamcast version, which is in `source/dreamcast`.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. To make it harder, change only `source/load.h`.
