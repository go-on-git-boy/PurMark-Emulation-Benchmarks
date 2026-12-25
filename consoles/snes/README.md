# SNES Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download SNES Benchmark.sfc](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/snes/SNES%20Benchmark.sfc)** (1 MB, for the Super Nintendo or Super Famicom)

It is a cartridge with the **Super FX chip** (GSU-2, 64 KB of work RAM, no battery). An emulator without that chip can't run it.

It needs no button and stays on its result screen. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result screen.** The game only knows the emulated
console's time, not the real one. At full speed it is 42 to 47 seconds, and the result screen shows which for your emulator.

![The title page, the four scenes and the result screen](pictures.png)

<details>
<summary><b>New in version 3</b></summary>

The Super FX chip still stood idle for part of the time in version 2. Now that time is filled. **Results of versions 1 and 2 can't be compared.**

- BATTLE: twice as many rays (240, so walls are one point wide), floor and ceiling with textures, moving mist, and 20 pictures a second instead of 15. The Super FX chip also sorts the robots and sparks and hides them behind the walls.
- FLIGHT: 13 flames and shields on top of the ships instead of 8.
- RACE: a third picture on up to three of the nearest cars and trees.
- CROWD: 12 figures with a hat or stars on top instead of 8.
- The result screen shows how long the run takes at full speed, because that depends on the emulator now.
- Repaired: version 2 mixed up the pictures of cars and trees when the console was late.

</details>

## The scenes

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

| Scene | Steps | What it loads |
|---|---|---|
| FLIGHT | 300, made for 30 a second | mode 7 land with a new matrix on every line, 30 pictures that the Super FX chip turns and scales anew in every step, haze made by adding colours, a change of video mode within the picture |
| RACE | 300, made for 30 a second | a road that is shifted and recoloured on every line, sky with haze, 72 cars and trees that the Super FX chip sorts, projects and draws |
| CROWD | 300, made for 30 a second | 100 figures that run, jump and bump into each other and 12 crystals, all 128 sprites of the console in use, three moving layers, a beam of light made of a window and added colours |
| BATTLE | 200, made for 20 a second | a maze with textured walls, floor and ceiling drawn by the Super FX chip (240 rays, 240 x 160 points), mist over it made by adding colours, robots and sparks as sprites |

All scenes play a tune on all 8 voices of the sound chip with echo. A program on the sound processor plays it.

## The result screen

| Name | Meaning |
|---|---|
| AT FULL SPEED | How long the run took in the emulated console's own time: 42.0 seconds in Snes9x, 43.0 in Mednafen's core Supafaust, 47.3 in bsnes, Mesen-S and Mednafen's other core. These three count the time of the Super FX chip more exactly, and BATTLE is slower there. A slow emulator doesn't change this number. |
| SCORE | That time x 1000 / your measured seconds. 1000 is full speed. |
| GAME FPS, lowest | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. 30, 30, 30, and for BATTLE 19.6 in Snes9x, 17.9 in Supafaust and 13 in the more exact ones. They depend on how exactly the emulator counts the time of the Super FX chip. |
| SAME RUN CHECK | A number made from the positions of everything that moves. **Version 3 has to show `EF4803C0`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run on computers, in these emulators of the libretro project: Snes9x, Snes9x 2010, bsnes, Mesen-S and both SNES cores of
  Mednafen. All full runs gave the right SAME RUN CHECK.
- Our [Snes9x core with a faster Super FX chip](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/snes-snes9x) gave the right number too, on a computer.
- We estimate the load on one core of an Anbernic RG35XX SP with the usual Snes9x: FLIGHT 73 %, RACE 62 %, CROWD 75 %, BATTLE 66 %. That is a calculation, not a measurement.
- **Version 3 has not been run on a handheld yet.** Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.4 seconds from the first scene to the result page instead of 42, with at most 72 % of one processor core, in the core Snes9x.
- It has not been run on a real console, and nobody has listened to version 3 yet.
- It is made for consoles with 60 pictures a second. One with 50 would take about 50 seconds from the first scene to the results.
- Where many sprites meet on one line, the console itself leaves some of them out (32 sprites or 34 tiles on a line).

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh "SNES Benchmark.sfc"` on Ubuntu 24.04 with the packages `python3` and `python3-pil`.
The new file is put into the folder `source`. `LLVM_MOS` has to be the folder of the llvm-mos compiler, from a release of the llvm-mos SDK (used: clang 24.0.0git, commit 5421e27).
This gives exactly the file above. With another version of the compiler it comes out a little different. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, the assembler for the Super FX chip, pictures, letters, sounds and tune were all made for this game. It contains no start-up code,
logo or data of the console's maker.

One part by others is linked into it: four small helpers of the llvm-mos SDK (multiply, divide, shift, fill), under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
