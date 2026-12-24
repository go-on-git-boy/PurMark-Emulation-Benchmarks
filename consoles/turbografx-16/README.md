# TurboGrafx-16 Benchmark, version 1

**[Download TurboGrafx-16 Benchmark.pce](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/consoles/turbografx-16/TurboGrafx-16%20Benchmark.pce)** (256 KB, for the TurboGrafx-16 / PC Engine)

It plays by itself, needs no button and no BIOS, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 60 | land with stripes that come nearer, every line of it is moved by itself and picks one of two pictures, a ship, others that turn away from each other, flakes |
| RACE | 30 | a road that bends, bent line by line in the same way, cars and trees in six sizes, sorted by distance |
| CROWD | 60 | figures that run, jump and push each other on floors, parts of the picture move at different speeds, water in waves |
| BATTLE | 20 | a maze, one ray for each column of 8 points, walls of stones, robots and sparks |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**Parts of some figures are missing at times.** The console can show only 16 sprites in one line. That is how it works and not a fault of the emulator.

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60, 30, 60 and 20. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 1 has to show `F44A421B`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs were made on computers in RetroArch's official x86 cores, and gave the right CHECK: Beetle PCE Fast, Beetle PCE, Beetle SuperGrafx and Geargrafx.

It has not been run on a handheld or on a real console yet.

## Build

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh pce "TurboGrafx-16 Benchmark.pce"` on Ubuntu 24.04 with `python3` and Pillow 13.0.0. `LLVM_MOS` has to be the folder of the
llvm-mos compiler. With another version of the compiler the file can come out a little different.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by NEC or Hudson.

One part by others is linked into it: the multiply and divide helpers of the llvm-mos compiler (compiler-rt), under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
