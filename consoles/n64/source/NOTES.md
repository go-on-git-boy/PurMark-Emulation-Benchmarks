# PurMark Emulation Benchmarks: Nintendo 64, version 5
File: `N64 Benchmark.z64` (NTSC). It starts by itself, needs no button and ends on its result page, about 47 seconds later at full speed.

## New in version 5
The PurMark look, taken line by line from the Dreamcast version: the same four scenes, figures, camera, colors, order, timing and music, at 60 pictures a second in every scene (version 4: 30). No words in the scenes, only a small bar that shows how far each one is. **Results of different versions can't be compared.**

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a cat falls upward out of its own mouth | a wide land with haze, loudspeakers that bend, tower of cats, two layers of mist, 90 clouds, sparks, eye screen |
| RACE | every car is driven by a smaller car, on a tongue | a living road with two layers of pictures, stacks of cars, 45 pairs of teeth, shadows |
| CROWD | the microphone tells the jokes, the comedian is its stand | a hall full of cats, one by one, brick wall, curtains, smoke, light rays |
| BATTLE | the band plays at its own funeral, seven cats hang on the strings | 4 musicians, 7 cats, walls of loudspeakers, calculated fire, 12 light beams, ice fog, shadows |

All scenes: stereo music, unpacked and mixed by the sound microcode while it plays.

## What is different from the Dreamcast, because this console can't do it
- 320x240 instead of 640x480, and smaller pictures on the things.
- Distant cars, teeth, cats and people have fewer triangles. Mist, ice and drool have every second point, the far road half the columns.
- Shadows fall on the ground and on the wall behind the comedian only.
- Sparks push each other every second step; arms and hair of the band bend in a few steps; the fire is calculated at half size on every second step.
- The result page has the same lines, but some are split in two, so that the letters stay readable.

## The result page
- REAL FPS: pictures a second of real time, LOWEST: the fewest in one real second. The game reads the clock that some N64 cartridges have; emulators give it the time of the device.
- SPEED: how fast the console's own time went. 100 % is a real console.
- GAME FPS: pictures a second in the console's time. 60.0 unless the emulated console itself is too slow.
- SCORE: 1000 x the geometric mean over the four scenes of REAL FPS / 60. 1000 is full speed.
- LAST TIME, BEST SCORE: kept in the cartridge's save memory.
- SAME RUN CHECK has to be **A92DDF01**. Another number means that the emulator calculated something differently.

What it can't show: pictures that the emulator or the player leaves out.

## Emulators it ran in (all on a computer, NOT on a handheld)
| Emulator | Check number | GAME FPS |
|---|---|---|
| Mupen64Plus-Next, official x86 build (commit 8623e49): this file at 640x480, and the same program with other music at 320x240, with other contents in the memory it starts with | A92DDF01 | 60.0 in all four scenes |
| Mupen64Plus-Next, the arm64 build for the RG35XX SP (speed-6), default options, in an ARM emulation | A92DDF01 | 60.0 in all four scenes |
**It does not start in ParaLLEl N64** (tried: build ba201e1, x86), and neither did version 4: that core does not accept our own start program.

## Load, calculated for the RG35XX SP
Busiest thread of the handheld's Mupen64Plus-Next on one Cortex-A53 core at 1.5 GHz, in % of that core, 16 pictures of each scene, both versions measured the same way:

| | scene 1 | scene 2 | scene 3 | scene 4 |
|---|---|---|---|---|
| version 5 | 83 | 91 | 86 | 90 |
| version 4 | 84 | 68 | 55 | 88 |

How long the graphics chip takes isn't in these numbers. The emulated console itself is busy for 86, 69, 71 and 86 % of a picture at most.

## Sound level
Every scene is equally loud, the shared level of all PurMark benchmarks. Measured in Mupen64Plus-Next: title -19.8, FLIGHT -20.1, RACE -20.2, CROWD -20.1, BATTLE -20.1 LUFS, highest peak -11.8 dBFS. The farts in CROWD are quiet: each one about 11 dB under the music, measured by recording a build without them. The result page is silent.

## Limits
- Made for emulators that imitate the graphics and sound microcodes (HLE). With exact ones (LLE) and on a real console there is no picture. The start code is our own too, a real console refuses it.
- The words "RSP Gfx ucode F3DEX fifo 2.08" are in the program because emulators recognise the kind of drawing commands by this text. Only the text is there, no code.
- It uses 2.7 of the 4 MB of memory, no Expansion Pak needed.

## Versions
- 5: check A92DDF01. - 4: check CEA9C1DC, in version-4/. - 3: check EA819064, in version-3/. - 1, 2: 2FB0369B.

## Build
Unpack `source.tgz`, then `bash source/build.sh OUT.z64` on Ubuntu 24.04. Needs gcc-mips-linux-gnu (used 12.4.0), binutils-mips-linux-gnu, gcc, ffmpeg, python3. A build from a clean copy gave exactly this file. `-DPART=0` to `3` repeats one scene without an end, for measuring.
Harder: `source/load.h` is the only file to change, it says how.
Sources and licenses of everything in it: `SOURCES.md`.
