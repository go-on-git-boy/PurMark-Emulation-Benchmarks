# Mega Duck Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Mega Duck Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/mega-duck/Mega%20Duck%20Benchmark.bin)** (128 KB, for the Mega Duck / Cougar Boy)

It plays by itself, needs no button and no BIOS, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 60 | land in perspective, every line moves by itself and changes its shades; ships, saucers, 40 flakes |
| RACE | 30 | a road bent line by line, 10 cars and 16 trees in several sizes |
| CROWD | 60 | 20 figures that run, jump and push each other on floors, parts of the picture move at different speeds, water in waves |
| BATTLE | 12 | a maze, one ray for each 4 points of the picture (40 rays), walls with stones, robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

This console is built much like a Game Boy, so this is version 2 of the [Game Boy Benchmark](../gb/) made for it. The check number is the same on purpose.

**Parts of some figures are missing at times.** The console can show only 10 things in one line. That is how it works and not a fault of the emulator.

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60, 30, 60 and 12. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 1 has to show `25293BC3`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: SameDuck.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.5 seconds from the first scene to the result page, full speed is 42.2, with at most 60 % of one processor core, in the core SameDuck.

It has not been run on a real console yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Mega Duck Benchmark.bin"` on Ubuntu 24.04 with the packages `sdcc` (4.2) and `python3`, and Pillow. This gives exactly the file above.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by the makers of the Mega Duck.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
