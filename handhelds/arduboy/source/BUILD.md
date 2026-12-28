# Build

`bash source/build.sh` on Ubuntu 24.04 with `gcc`, `gcc-avr` (7.3.0), `binutils-avr` (2.26), `avr-libc` (2.0.0) and `python3`
with `numpy`. It writes `Arduboy Benchmark.zip`, exactly the download, and `source/check.txt`. With another name ending
in `.hex` it writes only the game. `DEFS=-DNOFARTS` or `DEFS=-DNOMUSIC` leaves a sound out, for measuring loudness.

- `gen.py` draws the small pictures and takes places, movements and the tune from the Dreamcast version (`tools/show/`).
- `game.c` draws every picture and runs the show. Built with `-DHOST` it runs on a computer and writes every picture's
  memory; that run gives the check number that is built into the game.

## How it works and what was checked

- 30 pictures a second, each two sixtieths of the Dreamcast version's time. Grey is a fixed pattern of points.
- The check number is made from every byte of every picture up to the result page.
- Sound: two square voices, one on each speaker pin, and a short noise for the drum. In CROWD the farts are clicks one
  sample (64 millionths of a second) long, 18 dB under the music by level as measured from the emulator.
- The program, the pictures and the show's data take 26.7 KB of the 28 KB.
