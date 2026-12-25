# Virtual Boy Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Virtual Boy Benchmark.vb](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/virtual-boy/Virtual%20Boy%20Benchmark.vb)** (256 KB, for the Nintendo Virtual Boy)

It plays by itself, needs no button and no BIOS, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it takes 41.8 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as heavy as in version 1, or as much as the console can do, and there are no levels to choose. **Results of version 1 can't be compared.**

- FLIGHT: ships and saucers 60 (before: 24), flakes 100 (before: 40).
- RACE: cars 35 (before: 14), trees 100 (before: 40).
- CROWD: figures 150 (before: 60), crystals 30 (before: 12).
- BATTLE: robots 35 (before: 14), sparks 75 (before: 30); robots are seen twice as far away.
- The pictures have more detail (land, road, plants, clouds, stones), as much as the console's picture memory holds.
- BATTLE no longer shows parts of the picture before in the upper rows.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 50 | land with stripes that come nearer, every line of it is moved by itself for each eye and picks one of two pictures, a ship, others that turn away from each other, flakes; 160 things |
| RACE | 50 | a road that bends, bent line by line in the same way, cars and trees in six sizes, sorted by distance; 135 things |
| CROWD | 50 | figures that run, jump and push each other on floors, water in waves; 180 things |
| BATTLE | 50 | a maze, one ray for each column of 8 points, walls of stones, robots and sparks; 110 things |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

It draws one picture for each eye, with near things in front of far ones. Whether the depth looks right has not been checked with both eyes.

## The result page

| Name | Meaning |
|---|---|
| 41.8 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4180 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 50 everywhere. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `2091BE19`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs were made on computers in RetroArch's official x86 core Beetle VB, and gave the right CHECK. No other emulator was tested.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 41.8 seconds from the first scene to the result page, exactly as planned, with at most 49 % of one processor core, in the core Beetle VB. It has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`V810=/path/to/v810- bash source/build.sh vb "Virtual Boy Benchmark.vb"` on Ubuntu 24.04 with `python3` and Pillow 13.0.0. `V810` has to be the path of
[v810-gcc](https://github.com/jbrandwood/v810-gcc) 4.9.4 up to `v810-`.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by Nintendo.

One part by others is linked into it: helpers of GCC's libgcc, under the GPL 3 with the
[GCC Runtime Library Exception](https://www.gnu.org/licenses/gcc-exception-3.1.html), which allows using them in programs with any license.
