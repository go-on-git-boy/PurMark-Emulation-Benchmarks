# PurMark tools: one page

Make a console's benchmark from the Dreamcast show with as little reading and looking as possible. One word starts everything: `./pm`.

**Once on a computer:** `apt-get install -y ffmpeg imagemagick gcc sdcc gcc-arm-none-eabi` (compilers only for the consoles you make), `python3 -m pip install numpy pillow` (Python 3.12 or newer), emulator cores into a folder named by `CORES=`. Then `./pm setup`: draws the renderer from the Dreamcast source (20 seconds).

## Game pages

A page says only what a player needs: download, how to start it, the result page and check number, where it ran, known problems, license and credits. No scene descriptions, no comparison with the Dreamcast, no build story (that goes to `source/BUILD.md`). `package.py` and `pm3` do this through `userpage.py`; run `python3 userpage.py FOLDER` on a page written by hand.

## A new console

1. Copy the limits file in `consoles/` that is most like it, and set screen, colors, tiles, map, sound, cartridge size.
2. `./pm make consoles/NAME.toml made/NAME --draft`, look once at `preview.png`. Wrong colors: `[color] swap`. Then without `--draft`.
3. No part for this console in `engine/` yet: fill in the ten small functions of `console_new.c`, and write a start file and a `build_NAME.sh` (counted: 83 lines in all for Game Boy Advance, 234 for Master System, 264 for Game Boy; `console_sms.c`, `console_gb.c`, `console_gba.c` show how). Consoles with a Z80 take `logic_z80.s` along.
4. `./pm tune consoles/NAME.toml made/NAME`: finds the most the console can take at full speed, and sets the loudness.
5. `./pm game consoles/NAME.toml made/NAME`: makes, builds, runs, checks. One line when all is right, else only the faults.
6. Look once at `made/NAME/check/side-by-side.jpg`, at the seconds the line names. Repair, go to 5.
7. **Show the person `still-*.png` or `run.mp4` from the check: real pictures of the console's own game. Never `preview.png`, `figures.png` or `lines.png`.** What comes out of `make` is a start, not a finished look.
8. After the yes: `./pm package made/NAME made/NAME/check OUT`: game, pictures, README, source, credits.

**Small cartridge, no banks (32 KB):** `./pm figures` instead of 2: every figure alone as sprite data, and where it stands. The program is yours to write.
**Vectrex and other line consoles:** `./pm lines`: places and sizes only. The cats have to be drawn by hand; automatic lines fall into pieces.

## Checking what exists

| Command | What it does |
|---|---|
| `./pm check CORE GAME --expect 1A2B3C4D` | runs any PurMark game without a window, in seconds: scene times, new pictures a second, check number, loudness, likeness to the Dreamcast |
| `./pm all REPOSITORY [WORD]` | all published games that have a core here; prints only what is wrong |
| `./pm cores OLD.so NEW.so GAME...` | for core work: same pictures, same sound, how much faster. Less than 10 % is noise on a shared computer. Runs on the handheld too |
| `./pm left REPOSITORY` | which benchmarks still have the old look |

## Good to know

- The show itself is in `show/show.json` (order, times, colors, words, jokes, what the renderer can draw alone) and `show/show.npz` (camera and all figures for each of the 2400 steps). Don't retype it, don't measure pictures.
- Games made here put a block that starts with `PMRK` into the console's memory, so `check` reads the result without a picture. The check number is `22DCF01F` for all of them: they share `logic.h` with the Atari 7800.
- Likeness is only for finding the worst seconds. The published Master System game gets 72, the published Game Boy Advance game 86.
- Loudness depends on the emulator. Check in the core the handheld uses.
- Known limits: the Game Boy example reaches 56 to 60 steps a second, its game rules would need sm83 code like `logic_z80.s`. Without banks no film. Consoles with triangles (3DS, Wii ...) are better served by the Dreamcast's `scenes.h` itself, as on N64 and DS.
