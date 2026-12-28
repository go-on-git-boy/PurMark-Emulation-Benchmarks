# Build

`bash source/build.sh "Supervision Benchmark.sv"` on Ubuntu 24.04 with `python3`, numpy 2.5.3, Pillow 13.0.0 and cc65 2.18 (`ca65`, `ld65`). This gives
exactly the file above and writes `source/check.txt`. It reads the show's places and the tune from `tools/show/` in this repository.
Another version of numpy or Pillow can draw the pictures a little differently.

- `art.py`, `draw.py`: every picture in four shades; places, movements and timing come from the Dreamcast version.
- `build.py`: packs the cartridge (backdrops as pieces of 16 by 8 points, figures, a list for every picture, the recording) and works out the check number.
- `game.s`: the console's program.
- `music.bin`: RIFFAGE and the farts of CROWD as the sound hardware reads them. `python3 source/music.py CUTFOLDER` makes it again from the shared 48 kHz cut
  (`benchmark-cut-48000.wav` and `-without-farts.wav`); needed only when the recording changes. It also writes `bare.bin`, without the farts, for measuring.

## How it works and what was checked

- The console composes every picture in its own memory (backdrop, figures, lines) and has it copied to the display. Only the pieces of the backdrop that
  the last picture changed are set anew.
- FLIGHT and BATTLE are made for 12 pictures a second, the title, RACE and CROWD for 15.
- The check number is made from every eighth line of every composed picture, taking turns. Checked in Potator: every picture shown was, point for point, the one
  that `build.py` works out.
- The cartridge is 512 KB with the MAGNUM mapper. The recording lies in the first 128 KB, which is all the sound hardware can reach.
- Potator (commit 227c5f6) gets `JMP (table,X)` wrong, so the program doesn't use it.
- Sound: the CROWD farts are 10.6 dB under the music in the file made for the console, 9.3 dB measured from the emulator's sound. The whole comes out at -29 LUFS:
  four bits from one sample channel can't be much louder.
