# Atari 800 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Atari 800 Benchmark.xex](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/atari800/Atari%20800%20Benchmark.xex)** (28 KB, for the Atari 8 bit computers)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

No system file is needed: the emulator has a free system built in (Altirra), and the game ran with that.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is much heavier than in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

The number after "at" is how many new pictures the game makes a second.

| Scene | Version 1 | Version 2 |
|---|---|---|
| FLIGHT | 10 saucers and 3 ships at 20 | 24 saucers and 3 ships at 20 |
| RACE | 6 cars and 6 trees, up to 4 of them seen at once, at 20 | 12 cars and 12 trees, up to 12 of them seen at once, at 20 |
| CROWD | 24 figures at 15, half of them drawn in each picture | 48 figures at 10, all drawn in every picture |
| BATTLE | 6 robots at 4.9 | 16 robots and stones on the walls at 7.5 |

Repaired as well: robots stood too high and could be seen through walls.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 20 | a ground of stripes that comes nearer, saucers and ships |
| RACE | 20 | a road that bends, bent line by line, cars, striped land |
| CROWD | 10 | figures that run, jump and push each other on several floors |
| BATTLE | 7.5 | a maze, one ray for each strip of the picture, robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. The pictures a second are what the
old console can do. They don't mean that the emulator is slow.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS, LOWEST:** Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above (the lowest are rounded). Less means that the emulated console itself couldn't keep up.
- **Check number:** made from everything that moves. **Version 2 has to show `662C769A`**, and "as it should be". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right check number: Atari800.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.2 seconds from the first scene to the result page, full speed is 42, with at most 11 % of one processor core, in the core Atari800.

It has not been run on a real console yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh 800 "Atari 800 Benchmark.xex"` on Ubuntu 24.04 with python3. `LLVM_MOS` has to be the folder of the llvm-mos compiler, from a release
of the llvm-mos SDK (used: clang 24.0.0git, commit a40207a). With another version of the compiler the file can come out a little different.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The pictures, letters, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by Atari.

One part by others is linked into it: small helpers of the llvm-mos compiler, under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
