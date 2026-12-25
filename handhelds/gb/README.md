# Game Boy Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Game Boy Benchmark.gb](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/gb/Game%20Boy%20Benchmark.gb)** (128 KB, for the first Game Boy, in grey shades)

**It runs only in emulators that start without the console's own start program (boot ROM).** That program looks for the maker's logo in the
cartridge, and this file leaves the logo out on purpose, because it isn't ours. A real console refuses it for the same reason.

It plays by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

It is twice as heavy as version 1: the land and the road are seen about twice as far, more things move, and the maze is drawn twice as fine.
There are no levels to choose any more. **Results of version 1 can't be compared with these.**

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 60 | land in perspective, every line moves by itself and changes its shades, ships, saucers, 40 flakes |
| RACE | 30 | a road bent line by line, 10 cars and 16 trees in several sizes |
| CROWD | 60 | 20 figures that run, jump and push each other, parts of the picture that move at different speeds, water in waves |
| BATTLE | 12 | a maze, one ray for each of 40 columns, walls with stones, robots |

FLIGHT, RACE and CROWD change place and shades between two lines of the picture. An emulator without exact timing shows torn lines there.
It can hardly get heavier, because the scenes already fill 84 to 94 % of the console's time. With more to do, the console would only show fewer
pictures a second.

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**Parts of some figures are missing at times.** The console can show only 10 sprites in one line. That is how it works and not a fault of the emulator.

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = this time x 100 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60, 30, 60 and 12. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `25293BC3`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself. It doesn't test the
functions of the Game Boy Color, save memory or other cartridge chips.

## Where it runs

Full runs were made on computers in RetroArch's official x86 cores, and gave the right CHECK: Gambatte, SameBoy, mGBA, Gearboy and VBA-M.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.5 seconds from the first scene to the result page instead of 42.2, with at most 19 % of one processor core, in the core Gambatte. It has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Game Boy Benchmark.gb"` on Ubuntu 24.04 with the packages `sdcc` (4.2), `python3` and `python3-pil`. This gives exactly
the file above. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring, or `-DHEAVY=0` to make it as heavy as version 1.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. It isn't made or approved by Nintendo.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
