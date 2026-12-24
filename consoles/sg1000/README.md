# SG-1000 Benchmark, version 1

**[Download SG-1000 Benchmark.sg](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/consoles/sg1000/SG-1000%20Benchmark.sg)** (48 KB, for the Sega SG-1000)

It plays by itself, needs no button and no BIOS, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 15 | land with stripes that come nearer, up to 1,700 bytes of new colours for every picture, a ship, others that turn away from each other, flakes |
| RACE | 15 | a road that bends, in three shapes, with new colours for every picture, cars and trees in six sizes, sorted by distance |
| CROWD | 30 | figures that run, jump and push each other on floors |
| BATTLE | 6 | a maze, one ray for each column of 8 points, walls of stones, robots and sparks |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**Parts of some figures are missing at times.** The console can show only 4 sprites in one line. That is how it works and not a fault of the emulator.
It also can't move the picture behind them, so the land lives by its colours only and the road has three shapes.

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 15, 15, 30 and 6. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 1 has to show `B06A31C7`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs were made on computers in RetroArch's official x86 cores, and gave the right CHECK: Genesis Plus GX, PicoDrive, Gearsystem and SMS Plus GX.

It has not been run on a handheld or on a real console yet.

## Build

`bash source/build.sh sg "SG-1000 Benchmark.sg"` on Ubuntu 24.04 with the packages `sdcc` (4.2) and `python3`, and Pillow 13.0.0. This gives exactly the file above.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by Sega.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
