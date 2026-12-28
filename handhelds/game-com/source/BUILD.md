# Build

`bash source/build.sh "Game.com Benchmark.tgc"` on Ubuntu 24.04 with python3, numpy 2.5.3 and Pillow 13.0.0. This gives exactly the two files in the download:
the cartridge and, beside it, `gamecom.zip`. It reads the show from `tools/show` in this repository. Another version of numpy or Pillow can draw the pictures a little differently.

- `art.py`, `draw.py`: every picture, in four shades.
- `build.py`: packs the figures, the list of each picture, the sound, the check number and the start program.
- `play.s`: the console's program. `asm.py` and `sm8521.py` assemble it.
- `check.txt`: the check number of this build.

The cartridge is 1 MB and is read round again past its end, as a ROM of that size is.
