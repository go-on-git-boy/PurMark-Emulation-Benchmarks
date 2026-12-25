# ColecoVision Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ColecoVision Benchmark.col](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/colecovision/ColecoVision%20Benchmark.col)** (32 KB, for the ColecoVision)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**The emulator needs `colecovision.rom`, a copyrighted start program of the console, in the system folder. It is not in this download.** We ran the game only with a small
start program of our own (`source/mkstart.py`). **It is untested with the original.**

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is much heavier than in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

The number after "at" is how many new pictures the game makes a second.

| Scene | Version 1 | Version 2 |
|---|---|---|
| FLIGHT | 10 saucers at 20 | 16 saucers (with them all 32 figures of the chip are used) and moving hills at 30 |
| RACE | 6 cars and 8 trees at 6 | 12 cars and 12 trees at 7.5 |
| CROWD | 24 figures at 30 | 30 figures at 60 |
| BATTLE | 6 robots, view 16 rows high at 8.5 | 12 robots, view 20 rows high at 10 |

Most of the drawing is now written in Z80 assembler. The screen is dark while a scene is made ready.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 30 | a ground of stripes that comes nearer, saucers and ships |
| RACE | 7.5 | a road that bends, bent line by line, cars, striped land |
| CROWD | 60 | figures that run, jump and push each other on several floors |
| BATTLE | 10 | a maze, one ray for each strip of the picture, robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. The pictures a second are what the
old console can do. They don't mean that the emulator is slow.

**Parts of some figures flicker.** The picture chip shows only 4 figures in one line. That is how it works.
The cartridge asks the console to leave out its title page.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS, LOWEST:** Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above (the lowest are rounded). Less means that the emulated console itself couldn't keep up.
- **Check number:** made from everything that moves. **Version 2 has to show `01598877`**, and "as it should be". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right check number: Gearcoleco 1.8.3-7 and JollyCV 2.1.0, each with our own start program.

On one handheld, an Anbernic RG35XX SP with our own system, it ran at full speed with the right check number: 42.7 seconds instead of 42, with at most 29 % of one processor core. That was with our own start program too, and which core ran it wasn't noted.

It has not been run on a real console yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build-coleco.sh "ColecoVision Benchmark.col"` on Ubuntu 24.04 with sdcc (4.2) and python3. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The pictures, letters, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by Coleco.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
