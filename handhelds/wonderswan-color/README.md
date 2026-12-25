# WonderSwan Color Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download WonderSwan Color Benchmark.wsc](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/wonderswan-color/WonderSwan%20Color%20Benchmark.wsc)** (256 KB, for the WonderSwan Color)

It plays by itself, needs no button and no BIOS, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it takes 41.7 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as heavy as in version 1, or as much as the console can do, and there are no levels to choose. **Results of version 1 can't be compared.**

- FLIGHT: ships and saucers 40 (before: 16), flakes 60 (before: 24).
- RACE: cars 20 (before: 10), trees 56 (before: 28).
- CROWD: figures 70 (before: 28), crystals 15 (before: 6).
- BATTLE: robots 31 (before: 14), sparks 44 (before: 20); robots are seen twice as far away.
- The pictures have more detail (land, road, plants, clouds, stones), as much as the console's picture memory holds.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 75 | land with stripes that come nearer, every line of it is moved by itself and picks one of two pictures, near clouds in front, a ship, others that turn away from each other, flakes; 100 things |
| RACE | 75 | a road that bends, bent line by line in the same way, near clouds in front, cars and trees in six sizes, sorted by distance; 76 things |
| CROWD | 75 | figures that run, jump and push each other on floors, plants in front, parts of the picture move at different speeds, water in waves; 85 things |
| BATTLE | 37 | a maze, one ray for each column of 8 points, walls of stones, robots and sparks; 75 things |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**Parts of some figures are missing at times.** The console can show only 32 sprites in one line. That is how it works and not a fault of the emulator.
It shows 75.47 pictures a second. If your emulator turns that into 60, the time of a run stays the same.

## The result page

| Name | Meaning |
|---|---|
| 41.7 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4170 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 75, 75, 75 and 37. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `FE9711B3`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs were made on computers in RetroArch's official x86 core Beetle WonderSwan, and gave the right CHECK. No other emulator was tested.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.6 seconds from the first scene to the result page instead of 41.7, with at most 42 % of one processor core, in the core Beetle WonderSwan. It has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`WATCOM=/path/to/watcom bash source/build.sh wsc "WonderSwan Color Benchmark.wsc"` on Ubuntu 24.04 with the packages `nasm` and `python3`, and Pillow 13.0.0. `WATCOM` has to be
the folder of the Open Watcom 2 compiler. With another version of it the file can come out a little different.
Add `-dPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by Bandai.

No library and no code by others is linked into it.
