# NES Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download NES Benchmark.nes](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/nes/NES%20Benchmark.nes)** (288 KB, for the Nintendo Entertainment System / Famicom)

It is a cartridge with the MMC3 chip (mapper 4), which most emulators know.

It plays by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed, it takes 41.9 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

It is much heavier than version 1, and there are no levels to choose any more: the one run is what level 2 was before.
**Results of version 1 can't be compared with these.**

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 60 | land in perspective, 88 lines that each move by themselves, with new pictures from the cartridge 30 times a second, 14 ships and saucers, flakes |
| RACE | 30 | a road bent anew on every line and seen far, two colours for each line, 12 cars and 18 trees in 6 sizes |
| CROWD | 60 | 28 figures that run, jump and push each other, 12 crystals, three parts of the picture that move at different speeds, 32 lines of water in waves |
| BATTLE | 12 | a maze, one ray for each of 56 columns, two pages of picture in turn, 12 robots, 6 sparks |

It plays a tune with two tones, bass and noise, and with recorded drums in CROWD and BATTLE. All scenes use the line counter of the
MMC3 chip, and FLIGHT, RACE and CROWD change the picture between two lines, counted in processor cycles. An emulator without exact timing
shows torn lines there.

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**Some figures flicker.** The console can show only 8 sprites in one line. That is how it works and not a fault of the emulator.

It can hardly get heavier, because it already brings the console close to its limit. With more to do, the emulated console would only show
fewer pictures a second.

## The result page

| Name | Meaning |
|---|---|
| AT FULL SPEED | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = this time x 100 / your measured seconds.** The page does the first part of the sum for you. |
| CONSOLE FPS, lowest | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60, 30, 60 and 12. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `7AABB96A`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so **compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself. It doesn't test save
memory, other cartridge chips or the Famicom Disk System.

## Where it runs

All these full runs were made on computers and gave the right SAME RUN CHECK:

- FCEUmm: RetroArch's official x86 core, and an arm64 build (fb919fb)
- Nestopia, Mesen and QuickNES: RetroArch's official x86 cores

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.6 seconds from the first scene to the result page instead of 41.9, with at most 22 % of one processor core, in the core FCEUmm. It has not been run on a real console. It is made for consoles with 60 pictures a second (America, Japan). At 50
(Europe) the seconds on the result page are wrong and lines are torn.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh "NES Benchmark.nes"` on Ubuntu 24.04 with the packages `python3` and `python3-pil`.
`LLVM_MOS` has to be the folder of the llvm-mos compiler, from a release of the llvm-mos SDK. With another version of the compiler the file
can come out a little different. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring, or `-DHEAVY=0` to make it as heavy as version 1.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by Nintendo.

One part by others is linked into it: the multiply and divide helpers of the llvm-mos compiler (compiler-rt), under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
