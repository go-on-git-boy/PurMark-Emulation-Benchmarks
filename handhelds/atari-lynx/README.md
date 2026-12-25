# Atari Lynx Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Atari Lynx Benchmark.lnx](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/atari-lynx/Atari%20Lynx%20Benchmark.lnx)** (256 KB, for the Atari Lynx)

It plays by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as heavy as in version 1, or as much as the console can do, and there are no levels to choose. **Results of version 1 can't be compared.**

- FLIGHT: ships and saucers 21 (before: 12), flakes 28 (before: 16).
- RACE: cars 11 (before: 7), trees 16 (before: 14).
- CROWD: figures 48 (before: 24), crystals 12 (before: 6).
- BATTLE: robots 31 (before: 14), sparks 22 (before: 10); robots are seen twice as far away.
- The pictures have more detail (land, road, plants, clouds, stones), as much as the console's picture memory holds.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 30 | land with stripes that come nearer, every line of it is a picture of its own that the chip copies, a ship, others that turn away from each other, flakes; 49 things |
| RACE | 30 | a road that bends, bent line by line in the same way; cars and trees are one large picture each that the chip makes smaller, cars and trees in six sizes, sorted by distance; 27 things |
| CROWD | 30 | figures that run, jump and push each other on floors, water in waves; 60 things |
| BATTLE | 15 | a maze, one ray for each column of 4 points, walls of stones, robots and sparks, 40 upright strips of brick pictures, each made as high as it has to be by the chip; 53 things |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

Everything is drawn by the console's copying chip, the land and the walls too, as in many games for it.

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 30, 30, 30 and 15. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `D3F34840`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs were made on computers in RetroArch's official x86 cores, and gave the right CHECK:

- **Handy:** starts it without a BIOS file.
- **Beetle Lynx** and **Gearlynx:** want the console's BIOS file (`lynxboot.img`). Only version 1 was tested with them, with a stand-in for that file, not with a real one.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.4 seconds from the first scene to the result page instead of 42.2, with at most 26 % of one processor core, in the core Handy. It has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh lynx "Atari Lynx Benchmark.lnx"` on Ubuntu 24.04 with the packages `cc65` (2.19) and `python3`, and Pillow 13.0.0. `LLVM_MOS` has to be
the folder of the llvm-mos compiler. With another version of it the file can come out a little different.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or start program of the console's maker was copied, and the
game isn't made or approved by Atari.

Two parts by others are in it:

- the file's head and its first small loader (203 bytes) from the [cc65](https://cc65.github.io/) library, Copyright (C) 2011 Karri Kaksonen, under the
  [zlib license](https://github.com/cc65/cc65/blob/master/LICENSE)
- multiply and divide helpers of the llvm-mos compiler (compiler-rt), under the [Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt)
