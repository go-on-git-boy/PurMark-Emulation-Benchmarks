# Build

`bash source/build.sh "Gamate Benchmark.zip"` on Ubuntu 24.04 with `python3`, numpy 2.5.3, Pillow 13.0.0 and cc65 2.18 (`ca65`, `ld65`). This gives
exactly the download and writes `source/check.txt`. A second name after the first also saves the cartridge file by itself. It reads the show's places and the
tune from `tools/show/` in this repository. Another version of numpy, Pillow or zlib can give a slightly different file.

- `art.py`, `draw.py`: every picture in four shades; places, movements and timing come from the Dreamcast version.
- `build.py`: packs the cartridge (backdrops as cells of 8 by 8 points, figures, a list for every picture) and works out the check number.
- `game.s`: the console's program. `boot.s`: our own start file. `pack.py`: the download.
- `music.py`: RIFFAGE and the farts of CROWD for the sound chip, from `tools/show/notes.npz`. `NOFARTS=1` builds without the farts, `ONLYFARTS=1`
  with nothing else (both only for measuring).

## How it works and what was checked

- 1 KB of memory holds no picture. A list made at build time says, for each row of cells of 8 by 8 points, which cells changed. A cell with nothing in front
  goes from the cartridge to the display; the others are put together in 320 bytes (backdrop, figures, lines) and copied.
- The check number is read back from the display's memory: every eighth line after every picture, the eight taking turns.
- In MAME 0.264 the display's memory held, point for point, the picture `build.py` works out, after each of the pictures before the result page.
- Only instructions of the plain 6502 are used. Pictures are drawn into the visible memory: there is no room for a second one.
- Sound, measured in MAME with `-wavwrite` after taking out the steady offset: scenes -19.6 to -21.4 LUFS, peaks under -10 dBFS; every fart 10 dB or
  more under the music.
