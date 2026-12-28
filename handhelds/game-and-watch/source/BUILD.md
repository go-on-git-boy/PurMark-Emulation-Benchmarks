# Build

`bash source/build.sh "Game and Watch Benchmark.mgw"` with gcc, ffmpeg, python3 and numpy, on x86-64. It takes about 2 minutes and 2 GB of memory and gives the same file every time on the same system (made on Ubuntu 24.04).

- `dreamcast/`, `render/`: the Dreamcast version's drawing code and what makes it run on a computer. Every picture of the game comes from it, 320 by 240, one for every 2 steps.
The renderer here goes further than `tools/show/render` in one point: what it writes goes through two store queues as on the console. So the tongue road ripples and the see-through sheets look as in the Dreamcast version.
- `gen.py`: packs the pictures (for every 8 one whole picture, and for each the points that differ from it by more than one step of color), the letters, the song and `main.lua`.
- `main.lua`: plays them, calculates the game's rules (the same as `tools/engine/logic.h`, check number `22DCF01F`) and takes the time.
- `MUSIC=file.wav` takes another song (to measure the farts, one without them).

The file is not compressed on purpose: compressed with bzip2 (which the emulator can open) it is 37 MB instead of 90, but starting took 10 seconds instead of 0.2 on a computer.
