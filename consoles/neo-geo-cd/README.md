# Neo Geo CD Benchmark, version 1

**[Download Neo Geo CD Benchmark.zip](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/consoles/neo-geo-cd/Neo%20Geo%20CD%20Benchmark.zip)** (55 KB, for the Neo Geo CD)

Unpack it, copy `Neo Geo CD Benchmark.cue` and `Neo Geo CD Benchmark.iso` to your Neo Geo CD games, and open the `.cue`. Don't rename them.

It plays by itself, needs no button and in NeoCD no BIOS file, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it takes 42.3 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 60 | land with stripes that come nearer, every second line of it gets a new place and one of two lists of colours by an interrupt, a ship, others that turn away from each other, flakes |
| RACE | 60 | a road that bends, bent in the same way; cars and trees are made smaller by the chip, cars and trees in six sizes, sorted by distance |
| CROWD | 60 | figures that run, jump and push each other on floors, 44 of them, water in waves |
| BATTLE | 30 | a maze, one ray for each column of 5 points, walls of stones, robots and sparks, 64 upright strips of stone pictures, each made as high as it has to be by the chip |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

The disc has no music tracks. The tune is played by the console's sound chip.

## The result page

| Name | Meaning |
|---|---|
| 42.3 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4230 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60, 60, 60 and 30. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 1 has to show `2759AA87`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: NeoCD. That was with the simple BIOS built into
the emulator. **With the console's own BIOS files it is untested**, and they may refuse the disc, because it holds none of the maker's files or logos.
FBNeo wants those BIOS files, so the game is untested there too.

It has not been run on a handheld or on a real console yet. Nobody has listened to its sound yet.

## Build

`bash source/build.sh neocd "Neo Geo CD Benchmark.cue"` on Ubuntu 24.04 with `gcc-m68k-linux-gnu` (13.3), `sdcc` (4.2), `python3` and Pillow 13.0.0. This gives exactly the files in the download.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by SNK.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
