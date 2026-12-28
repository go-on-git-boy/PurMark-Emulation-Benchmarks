# Build

`bash source/build.sh "Pokemon mini Benchmark.min"` on a computer with `python3` and `numpy`. This gives exactly the file above and writes `source/check.txt`.
It reads the show's places and the tune from `tools/show/` (`show.npz`, `notes.npz`).

- `art.py` draws every picture as a background plus figures and lines; places and movements come from the Dreamcast version.
- `build.py` packs them into a 512 KB cartridge and makes the sound of every picture. `NOFARTS=1` builds without the farts; `SHOW_PICTURES=file.npy` also saves the expected picture memory of every picture.
- `game.s` is the console's program, `asm.py` and `s1c88.py` assemble it.

## How it works and what was checked

- 36 pictures a second (every second refresh of the 72 Hz screen). Grey is a point that is dark in every other picture.
- The beeper has one voice and three levels (off, half, full). It plays the riff and the drum on half, as very short pulses. In CROWD every third picture can be a fart instead: a slow click train, about 9 dB under the music by level.
- The check number is made from half of the picture memory, taking turns, after every picture.
