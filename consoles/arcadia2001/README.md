# Arcadia 2001 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Arcadia 2001 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/arcadia2001/Arcadia%202001%20Benchmark.bin)** (8 KB, for the Emerson Arcadia 2001)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

No system file is needed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 17 | lines of land that come nearer, saucers and ships |
| RACE | 10 | a road that bends, cars |
| CROWD | 17 | figures that run and jump on floors, over rows of waving ones |
| BATTLE | 7 | a maze, one ray for each strip of the picture, robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. The pictures a second are what the
old console can do. They don't mean that the emulator is slow.

It is made for 50 pictures a second, the emulator's default. At 60 the same run is over sooner.

Every scene starts with about one empty second. Letters are the ones built into the picture chip.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- It shows no pictures a second, because the program doesn't count them.
- **Check number:** made from everything that moves. **Version 1 has to show `3A43F5D2`**, and "right". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right check number: AmiArcadia 4.60.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 41.4 seconds from the first scene to the result page, full speed is 42, with at most 31 % of one processor core, in the core AmiArcadia. It has not been run on a real console. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Arcadia 2001 Benchmark.bin"` on Ubuntu 24.04 with python3 and Python's own library. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The other pictures, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by the makers of the Arcadia 2001.

No library is linked in. The compiler and assembler in `source` were made for these games too.
