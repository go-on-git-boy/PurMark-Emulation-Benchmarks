# Wolf Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Wolf Engine Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/wolf3d/Wolf%20Engine%20Benchmark.zip)** (514 KB, for the engine ECWolf)

1. Unpack it into a folder of its own. `Wolf Engine Benchmark.pk3` and `wolf3d.bin` have to lie side by side.
2. Open `Wolf Engine Benchmark.pk3`.
3. **Press A three times:** on the title page, on "New game" and on "Start the benchmark". This engine always stops at its menu, so it can't start without a button.

**About `wolf3d.bin`:** the engine starts an add-on only beside a game that it knows, and it looks for this file name. Ours holds only two lines of our own text. **It needs no file of Wolfenstein 3D, and nothing of Wolfenstein 3D is in it.** If you have the real game, don't put our files into its folder, and don't replace its `wolf3d.bin`.

After that it plays by itself and stays on its result page. Don't press anything during the run. At full speed it takes about **47 seconds** from the last press of A to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **SCORE:** counted by the engine, at the bottom left. Every figure that is hit adds to it. **Version 2 has to show 3590.** Another score means that the engine calculated something differently.
- It shows no pictures a second, because a game file for this engine can't count them.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of ECWolf on a computer gave the right score.

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 42.2 seconds from the first scene to the result page, full speed is 42, in ECWolf, with "Core Sync" on Native in NextUI's player.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The level, figures, walls, colours, sounds, letters and program were all made for this game. The names of some parts in the file, such as `TITLEPIC`, are the ones the
engine asks for. The game isn't made or approved by the owners of Wolfenstein 3D.

No library is in the files.
