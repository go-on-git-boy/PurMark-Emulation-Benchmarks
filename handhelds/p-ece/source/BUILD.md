# Build

`bash source/build.sh "P-ECE Benchmark.pfi"` on Ubuntu 24.04 with python3 3.12, numpy 2.5.3 and Pillow 13.0.0. This gives exactly the file above and writes `source/check.txt`.
It reads the show's places from `tools/show` in this repository. Another version of numpy or Pillow can draw the pictures a little differently.

- `art.py`, `draw.py`: every picture, in four shades. Places and movements come from the Dreamcast version.
- `build.py`: packs the figures, the list of figures and lines of every picture and the check number.
- `game.s`: the console's program. `asm.py` and `s1c33.py` assemble it.
- `music.adpcm`: the sound, made once by `music.py` from the shared 50 seconds of the track (mono, 10667 a second, 4 bits each).

## How it works

- 60 pictures a second. Every picture is put together by the processor from a background, figures and lines; the check number goes through every word of every picture.
- `PHASE` in `build.py` delays the start of the picture clock by half a picture, so that no picture goes to the display at the edge of a screen refresh of the emulator.
- The sound plays through the console's own pulse width output, 32000 values a second.
