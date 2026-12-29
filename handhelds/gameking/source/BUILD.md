# Build

`bash source/build.sh "GameKing Benchmark.zip"` on Ubuntu 24.04 with `python3`, numpy 2.5.3 and cc65 2.18 (`ca65`, `ld65`). This gives
exactly the download and writes `source/check.txt`. A second name after the first also saves the cartridge file by itself. It reads the show's places and
the jokes' loudness from `tools/show/` in this repository. Another version of zlib can pack a slightly different file.

- `art.py`: every picture in four shades, drawn for 48 by 32 points; places, movements and timing come from the Dreamcast version.
- `build.py`: packs the cartridge (backgrounds, figures, a list for every picture, the music) and works out the check number.
- `game.s`: the console's program. `boot.s`: our own start file. `pack.py`: the download.
- `music.bin`: RIFFAGE and the farts of CROWD, 8 bits, 7500 a second. `python3 source/music.py CUTFOLDER` makes it again from the shared 48 kHz cut
  (needs ffmpeg; only when the recording changes). It also writes `bare.bin`, without the farts: `SOUND=bare.bin` builds with it, for measuring.

## How it works and what was checked

- 60 pictures a second. The console copies a background, sets the figures and draws the lines into the one of two pictures that isn't shown, adds all
  384 bytes to the check number and shows it.
- The sound is a byte to the DAC 7500 times a second from the clock's interrupt. The same interrupt counts the sixtieths that the game times itself by.
  At the start of each scene the music is set to that scene, so a slow run doesn't move it.
- The cartridge is 1 MB, shown to the processor 32 KB at a time. About 0.6 MB of it are used.
- In MAME 0.264 the display showed, point for point, the picture `build.py` works out, one in every sixtieth, for all 2760 pictures before the result
  page. With every picture made to take two sixtieths the result page showed 30 and 30 with the same OK; with one byte of the cartridge changed it showed NO.
- Sound, measured in MAME with `-wavwrite`: the title and the scenes -18.9 to -21.2 LUFS, peaks under -8 dBFS; every fart 10 to 11 dB under the music.
  MAME plays only the DAC of this chip; a real console's sound has not been heard.
