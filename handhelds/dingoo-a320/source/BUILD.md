# Build

`bash source/build.sh "Dingoo A320 Benchmark.app"` on Ubuntu 24.04 with `gcc-mipsel-linux-gnu` (12.4), python3, numpy and Pillow 13.0.0. It gives the same file every time on the same system.

The scenes are the Dreamcast version's staging in whole numbers (`scenes.h`, `draw.h`, first written for the PlayStation version). The console has no chip for triangles, so the processor turns the points (`gte.h`) and draws every surface itself (`gpu.h`).

`-DPART=0` to `3` repeats one scene. The loudness of the music: `GAIN=n` before the command (256 is as recorded).
