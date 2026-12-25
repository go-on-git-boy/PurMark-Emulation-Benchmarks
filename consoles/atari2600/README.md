# Atari 2600 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Atari 2600 Benchmark.a26](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/atari2600/Atari%202600%20Benchmark.a26)** (16 KB, for the Atari 2600)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

No system file is needed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is much heavier than in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

The number after "at" is how many new pictures the game makes a second.

| Scene | Version 1 | Version 2 |
|---|---|---|
| FLIGHT | 14 saucers and 3 ships | 42 saucers and 3 ships |
| RACE | 2 cars | 4 cars, two of them in each picture by turns |
| CROWD | 31 figures | 60 figures |
| BATTLE | unchanged | unchanged |

BATTLE is full: the lines of the picture leave no time for a second robot, and a faster view (tried: 14, 16 and 18 instead of 20 slices of work) did not get done in time in every step. In RACE the road needs three of the chip's five movable things.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 60 | a ground of stripes that comes nearer, saucers and ships |
| RACE | 60 | a road that bends, bent line by line, cars, striped land |
| CROWD | 60 | figures that run, jump and push each other on several floors |
| BATTLE | 6 | a maze, one ray for each strip of the picture, robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. The pictures a second are what the
old console can do. They don't mean that the emulator is slow.

Small black marks at the left edge come from the console's way to move figures. That isn't a fault.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS:** fixed numbers, because the console has no room to count. LATE appears if the work for a picture didn't get done in time.
- **Check number:** made from everything that moves. **Version 2 has to show `21AD7F6F`**, and "right". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right check number: Stella 2014 and Stella.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.4 seconds from the first scene to the result page instead of 42, with at most 22 % of one processor core, in the core Stella 2014. It has not been run on a real console. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Atari 2600 Benchmark.a26"` on Ubuntu 24.04 with cc65 (2.19) and python3. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The pictures, letters, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by Atari.

One part by others is linked into it: small helpers from the library of the cc65 compiler ([zlib license](cc65-LICENSE.txt)).
