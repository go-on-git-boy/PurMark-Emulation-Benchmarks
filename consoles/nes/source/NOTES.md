# PurMark Emulation Benchmarks: NES, version 5
File: `NES Benchmark.nes` (768 KB) for the Nintendo Entertainment System / Famicom. The cartridge has the MMC3 chip (mapper 4), 512 KB program and music, 256 KB pictures, 8 KB RAM. Header: NES 2.0. No save memory. It plays by itself and ends on its result page. No button does anything.

## New in version 5
The same show as the Dreamcast version (PurMark version 3 there): same scenes, figures, places, camera, colors and order. The pictures are clean pixel art: flat colors and dark outlines, no mixed dots. The figures were drawn by the Dreamcast game's own program on a computer, without textures and at the console's size, then every color was set to one of the NES's own. (Version 4 had the same scenes made of dots and was only online for a few minutes.) Still 60 pictures a second in all four scenes. No words in the scenes, only the small bar. **Results of different versions can't be compared.**

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a chain of cats, each out of the mouth of the one below, comes closer | the chain as a film of 26 pictures, written while the other page is shown; 53 loudspeakers that come past in perspective; a land of 40 lines that each move by themselves; the eye; sparks |
| RACE | every car is driven by a smaller car, on a tongue between teeth | a bend for each of 112 lines with pictures of their own, stacks of cars that hop, finish line, eye |
| CROWD | the microphone tells the jokes, its stand is the comedian; the laughter walks in | 512 pieces above, 88 lines that ripple, an audience that jumps and opens its eyes |
| BATTLE | the band plays at its own funeral, kittens jump on the strings | 512 pieces above, four pictures of the band, 88 lines of stage and audience, 7 kittens, 4 eyes |

**What the console can't do like the Dreamcast**
- 4 sets of 3 colors for the background, 1 set for each square of 16 points: large flat areas in few colors, the title page is black behind the cat instead of dark purple.
- 8 sprites of 8 points in one line: loudspeakers and kittens flicker when more stand side by side; the cars behind the first one are a little smaller than on the Dreamcast, so that only about 1 % of them flickers (calculated); fewer loudspeakers and cars, 7 kittens; the kittens' strings are only in the background.
- No turning or tilting camera for a picture made of pieces: the stage of BATTLE stands straight and still, the finish line of RACE stands still.
- Nothing see-through: no light beams, no mist.
- The chain of cats moves in 26 steps, the teeth of the result page close in 4.

**The music** is the real recording, played by the console's sample channel from start to end, with the noise channel for what the sample channel can't do. Each scene has its own riff and fades in and out.

## How to measure
1. Take the time from the first picture of FLIGHT to the result page with a watch.
2. Speed in per cent = 4193 / your seconds. 41.9 seconds are 100 %.
3. SAME RUN CHECK has to be **02F0F0E0**, "as it should be" stands below it. Another number means that the emulator calculated something differently.

NES FPS and LOWEST are counted in the console's own time: 60 in every scene. Less means that the emulated console itself couldn't keep up, not that the emulator is slow.
What it can't show: the real speed without a watch, pictures that the emulator or the player leaves out, and faults in the picture itself.
Some things flicker: the console can show only 8 sprites in one line. That isn't a fault of the emulator.

## Emulators it ran in
| Emulator | Check number | Pictures a second |
|---|---|---|
| FCEUmm ea78c54, official arm64 build, default options, in an ARM emulation | 02F0F0E0 | 60.0 in all |
| FCEUmm, official x86 build | 02F0F0E0 | 60.0 in all |
| Nestopia, official x86 build | 02F0F0E0 | 60.0 in all |
| Mesen, official x86 build | 02F0F0E0 | 60.0 in all |
| QuickNES, official x86 build | 02F0F0E0 | 60.0 in all |

The x86 runs had other contents in the memory the emulator starts with (MALLOC_PERTURB_=85). Pictures of every scene were looked at in FCEUmm and Mesen: no torn lines.

**Load on the RG35XX SP's processor**, calculated with the arm64 build of FCEUmm on a Cortex-A53 at 1.5 GHz, million cycles a picture, FLIGHT, RACE, CROWD, BATTLE: version 5 2.24, 2.24, 2.15, 2.22 (9 % of a core); version 3 2.28, 2.19, 2.19, 2.15; version 2 2.11, 2.00, 2.14, 1.93. **Not run on the handheld yet. Nobody has listened to it yet.**

## Sound level
Shared level of all PurMark benchmarks: -20 LUFS, 1.5 more or less, no peak above -4 dBFS. It is set for FCEUmm, the emulator on the handheld. FLIGHT, RACE, CROWD, BATTLE at the emulators' own output:

| Emulator | LUFS | Highest peak |
|---|---|---|
| FCEUmm | -21.3, -20.7, -18.9, -21.0 | -7.9 dBFS |

**The farts in CROWD are quiet:** each one is 10 dB below the music that plays at that moment (calculated from the sound that goes into the console's sample channel; before, they were about as loud as the music). The rest of the music is the same as in version 3. There Nestopia was about 2 dB quieter, Mesen 2 dB louder and QuickNES 3 dB quieter: the emulators turn the same console sound into different levels.

## Limits
- Not run on a real console. Made for 60 pictures a second (America, Japan). At 50 (Europe) the seconds are wrong and lines are torn.
- FLIGHT, RACE, CROWD and BATTLE change the picture between two lines, counted in processor cycles, with the cycles the sample channel takes. An emulator without exact timing shows torn lines.
- Not made or approved by Nintendo; no logo or program was copied.

## Build
Unpack `source.tgz`, then `LLVM_MOS=/path/to/llvm-mos bash source/build.sh "NES Benchmark.nes"` on Ubuntu 24.04. Needs llvm-mos, python3, python3-pil, python3-numpy. A build from a clean copy gave exactly this file. **Take the source out of the archive**, the project folder adds marks to some files.
Harder: `source/load.h` is the only file to change. `-DPART=0` to 3 repeats one scene without an end, `-DTIME` adds how full the console was to the result page. `plain.npz` holds the figures and scenes as the Dreamcast game's program drew them without textures, `master/` is how they were made (not needed for a build). `riffs.bin` is the encoded music; `sound.py MUSIC.wav` with `dpcm.c` makes it from the music file that `music-cut.py` cuts out of the track (needs scipy and ffmpeg).
Sources and licenses: `SOURCES.md`.
