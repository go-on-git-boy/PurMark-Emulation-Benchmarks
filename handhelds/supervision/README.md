# Supervision Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Supervision Benchmark.sv](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/supervision/Supervision%20Benchmark.sv)** (128 KB, for the Watara Supervision)

It plays by itself, needs no button and no BIOS, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as heavy as in version 1, or as much as the console can do, and there are no levels to choose. **Results of version 1 can't be compared.**

- FLIGHT: ships and saucers 18 (before: 10), flakes 22 (before: 12).
- RACE: cars 14 (before: 6), trees 28 (before: 12).
- CROWD: figures 32 (before: 14), crystals 12 (before: 5).
- BATTLE: robots 25 (before: 14), sparks 18 (before: 10); robots are seen twice as far away.
- To move all that the console needs more time: FLIGHT 15 pictures a second (before: 20), RACE 15 pictures a second (before: 20), CROWD 15 pictures a second (before: 20).
- The pictures have more detail (land, road, plants, clouds, stones), as much as the console's picture memory holds.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 15 | land with stripes that come nearer, every second line of it is moved by itself and takes one of two sets of greys, a ship, others that turn away from each other, flakes; 40 things |
| RACE | 15 | a road that bends, bent line by line in the same way, cars and trees in six sizes, sorted by distance; 42 things |
| CROWD | 15 | figures that run, jump and push each other on floors, water in waves; 44 things |
| BATTLE | 12 | a maze, one ray for each column of 4 points, walls of stones, robots and sparks, 40 upright strips; 43 things |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

This console has no chip that draws, so its processor puts every picture together. That is why there are only 12 to 15 a second.

The emulator makes 60 pictures a second, a real console 61. The times here are those of the emulator.

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 15, 15, 15 and 12. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `8181C51B`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: Potator.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.8 seconds from the first scene to the result page, full speed is 42.2, with at most 11 % of one processor core, in the core Potator.

It has not been run on a real console yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh sv "Supervision Benchmark.sv"` on Ubuntu 24.04 with `python3` and Pillow 13.0.0. `LLVM_MOS` has to be the folder of the
llvm-mos compiler (commit a40207a3 was used). With another version of the compiler the file can come out a little different.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by Watara.

One part by others is linked into it: the multiply and divide helpers of the llvm-mos compiler (compiler-rt), under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
