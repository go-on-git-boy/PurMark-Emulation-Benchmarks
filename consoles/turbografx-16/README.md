# TurboGrafx-16 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download TurboGrafx-16 Benchmark.pce](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/turbografx-16/TurboGrafx-16%20Benchmark.pce)** (256 KB, for the TurboGrafx-16 / PC Engine)

It plays by itself, needs no button and no BIOS, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as heavy as in version 1, or as much as the console can do, and there are no levels to choose. **Results of version 1 can't be compared.**

- FLIGHT: the same number of things, because the console can't show more than 64 at once and it already did at 60 pictures a second.
- RACE: cars 20 (before: 10), trees 56 (before: 28).
- CROWD: figures 64 (before: 32), crystals 16 (before: 8).
- BATTLE: robots 19 (before: 14), sparks 24 (before: 20); robots are seen twice as far away.
- To move all that the console needs more time: CROWD 30 pictures a second (before: 60).
- The pictures have more detail (land, road, plants, clouds, stones), as much as the console's picture memory holds.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 60 | land with stripes that come nearer, every line of it is moved by itself and picks one of two pictures, a ship, others that turn away from each other, flakes; 34 things |
| RACE | 30 | a road that bends, bent line by line in the same way, cars and trees in six sizes, sorted by distance; 76 things |
| CROWD | 30 | figures that run, jump and push each other on floors, parts of the picture move at different speeds, water in waves; 80 things |
| BATTLE | 20 | a maze, one ray for each column of 8 points, walls of stones, robots and sparks; 43 things |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**Parts of some figures are missing at times.** The console can show only 16 sprites in one line. That is how it works and not a fault of the emulator.

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60, 30, 30 and 20. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `A817A8F2`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs were made on computers in RetroArch's official x86 cores, and gave the right CHECK: Beetle PCE Fast, Beetle PCE, Beetle SuperGrafx and Geargrafx.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.2 seconds from the first scene to the result page, exactly as planned, with at most 26 % of one processor core, in the core Beetle PCE Fast. It has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh pce "TurboGrafx-16 Benchmark.pce"` on Ubuntu 24.04 with `python3` and Pillow 13.0.0. `LLVM_MOS` has to be the folder of the
llvm-mos compiler. With another version of the compiler the file can come out a little different.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by NEC or Hudson.

One part by others is linked into it: the multiply and divide helpers of the llvm-mos compiler (compiler-rt), under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
