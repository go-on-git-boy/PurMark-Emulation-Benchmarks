# SuperGrafx Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download SuperGrafx Benchmark.sgx](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/supergrafx/SuperGrafx%20Benchmark.sgx)** (256 KB, for the PC Engine SuperGrafx)

**Some emulators need a setting for it, or the picture turns black after the title page.** See [Where it runs](#where-it-runs).

It plays by itself, needs no button and no BIOS, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as heavy as in version 1, or as much as the console can do, and there are no levels to choose. **Results of version 1 can't be compared.**

- FLIGHT: ships and saucers 60 (before: 40), flakes 60 (before: 40).
- RACE: cars 28 (before: 14), trees 80 (before: 40).
- CROWD: figures 160 (before: 80), crystals 28 (before: 14).
- BATTLE: robots 18 (before: 14), sparks 25 (before: 20); robots are seen twice as far away.
- To move all that the console needs more time: RACE 20 pictures a second (before: 30), CROWD 20 pictures a second (before: 30).
- The pictures have more detail (land, road, plants, clouds, stones), as much as the console's picture memory holds.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 30 | land with stripes that come nearer, every line of it is moved by itself; the second picture chip adds near clouds and more things, a ship, others that turn away from each other, flakes; 120 things |
| RACE | 20 | a road that bends, bent line by line, near clouds in front, cars and trees in six sizes, sorted by distance; 108 things |
| CROWD | 20 | figures that run, jump and push each other on floors on both picture chips, plants in front, water in waves; 188 things |
| BATTLE | 20 | a maze, one ray for each column of 8 points, walls of stones, robots and sparks, the inside of a machine in front; 43 things |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**Parts of some figures are missing at times.** The console can show only 16 sprites in one line. That is how it works and not a fault of the emulator.
It is only for the SuperGrafx and doesn't run on a TurboGrafx-16 / PC Engine.

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 30, 20, 20 and 20. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `818BE556`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs were made on computers in RetroArch's official x86 cores. Geargrafx and Beetle SuperGrafx gave the right CHECK:

- **Geargrafx:** starts it without any setting.
- **Beetle SuperGrafx** (Mednafen SuperGrafx): switch on the core option that forces SuperGrafx emulation (`sgx_forcesgx`) and start the game again.
  Without it the picture turns black after the title page, because the core then emulates a normal PC Engine.

**Beetle PCE** in RetroArch doesn't run it: it has no such option, and the picture turned black after the title page.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.1 seconds from the first scene to the result page, full speed is 42.2, with at most 24 % of one processor core, in the core Beetle SuperGrafx. It has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh sgx "SuperGrafx Benchmark.sgx"` on Ubuntu 24.04 with `python3` and Pillow 13.0.0. `LLVM_MOS` has to be the folder of the
llvm-mos compiler. With another version of the compiler the file can come out a little different.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by NEC or Hudson.

One part by others is linked into it: the multiply and divide helpers of the llvm-mos compiler (compiler-rt), under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
