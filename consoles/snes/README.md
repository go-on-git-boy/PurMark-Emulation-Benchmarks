# SNES Benchmark, version 2

**[Download SNES Benchmark.sfc](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/consoles/snes/SNES%20Benchmark.sfc)** (512 KB, for the Super Nintendo or Super Famicom)

It is a cartridge with the **Super FX chip** (GSU-2, 64 KB of work RAM, no battery). An emulator without that chip can't run it.

It needs no button and stays on its result screen. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result screen.** The game only knows the emulated
console's time, not the real one. At full speed it is 42 seconds.

![The title page, the four scenes and the result screen](pictures.png)

## New in version 2

The one run is much heavier than in version 1, and there are no levels to choose. The main processor and the Super FX chip now work at
the same time in every scene. **Results of version 1 can't be compared.**

- FLIGHT: 34 ships instead of 24, 17 of them turned and scaled at once, with 8 flames and shields on top.
- RACE: 20 cars and 52 trees instead of 10 and 26. The Super FX chip sorts them, turns and scales the nearest 11, and bends the road at every line.
- CROWD: 100 figures instead of 80, 17 of them turned and scaled, 8 with a hat or stars on top.
- BATTLE: a maze four times as large with twice the view, a larger picture, 15 pictures a second instead of 12, 32 robots instead of 16.
- Sound: version 1 played the tune wrongly and without its echo, and some emulators added a steady noise. Both are repaired.

## The scenes

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

| Scene | Steps | What it loads |
|---|---|---|
| FLIGHT | 300, made for 30 a second | mode 7 land with a new matrix on every line, 25 pictures that the Super FX chip turns and scales anew in every step, haze made by adding colours, a change of video mode within the picture |
| RACE | 300, made for 30 a second | a road that is shifted and recoloured on every line, sky with haze, 72 cars and trees that the Super FX chip sorts, projects and draws |
| CROWD | 300, made for 30 a second | 100 figures that run, jump and bump into each other and 12 crystals, all 128 sprites of the console in use, three moving layers, a beam of light made of a window and added colours |
| BATTLE | 144, made for 15 a second | a maze with textured walls drawn by the Super FX chip (120 rays, 240 x 160 points), a new background colour on every line, robots and sparks as sprites |

All scenes play a tune on all 8 voices of the sound chip with echo. A program on the sound processor plays it.

## The result screen

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, lowest | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. About 30, 30, 30 and 14.5. They depend on how exactly the emulator counts the time of the Super FX chip. |
| SAME RUN CHECK | A number made from the positions of everything that moves. **Version 2 has to show `DB2A72D6`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run on computers, in these emulators of the libretro project: Snes9x, Snes9x 2010, bsnes, Mesen-S and both SNES cores of
  Mednafen. All full runs gave the right SAME RUN CHECK. All except Mednafen's second core were also run as RetroArch's official x86 cores
  of 2026-12-24 with their default settings.
- On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.4 seconds from the first scene to the result page instead of 42, with at most 72 % of one processor core, in the core Snes9x. Our [Snes9x core with a faster Super FX chip](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/snes-snes9x) hasn't been run there yet. The benchmark has not been run on a real console.
- It is made for consoles with 60 pictures a second. One with 50 would take about 50 seconds from the first scene to the results.
- Where many sprites meet on one line, the console itself leaves some of them out (32 sprites or 34 tiles on a line).

## Build

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh "SNES Benchmark.sfc"` on Ubuntu 24.04 with the packages `python3` and `python3-pil`.
The new file is put into the folder `source`. `LLVM_MOS` has to be the folder of the llvm-mos compiler, from a release of the llvm-mos SDK (used: clang 24.0.0git, commit a40207a).
With another version of the compiler the file can come out a little different. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, the assembler for the Super FX chip, pictures, letters, sounds and tune were all made for this game. It contains no start-up code,
logo or data of the console's maker.

One part by others is linked into it: four small helpers of the llvm-mos SDK (multiply, divide, shift, fill), under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
