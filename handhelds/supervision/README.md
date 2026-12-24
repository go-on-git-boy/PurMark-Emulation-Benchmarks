# Supervision Benchmark, version 1

**[Download Supervision Benchmark.sv](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/handhelds/supervision/Supervision%20Benchmark.sv)** (128 KB, for the Watara Supervision)

It plays by itself, needs no button and no BIOS, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 20 | land with stripes that come nearer, every second line of it is moved by itself and takes one of two sets of greys, a ship, others that turn away from each other, flakes |
| RACE | 20 | a road that bends, bent line by line in the same way, cars and trees in six sizes, sorted by distance |
| CROWD | 20 | figures that run, jump and push each other on floors, 14 of them, water in waves |
| BATTLE | 12 | a maze, one ray for each column of 4 points, walls of stones, robots and sparks, 40 upright strips |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

This console has no chip that draws, so its processor puts every picture together. That is why there are only 20 a second.

The emulator makes 60 pictures a second, a real console 61. The times here are those of the emulator.

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 20, 20, 20 and 12. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 1 has to show `E2CC889C`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: Potator.

It has not been run on a handheld or on a real console yet. Nobody has listened to its sound yet.

## Build

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh sv "Supervision Benchmark.sv"` on Ubuntu 24.04 with `python3` and Pillow 13.0.0. `LLVM_MOS` has to be the folder of the
llvm-mos compiler (commit a40207a3 was used). With another version of the compiler the file can come out a little different.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by Watara.

One part by others is linked into it: the multiply and divide helpers of the llvm-mos compiler (compiler-rt), under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
