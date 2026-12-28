# Nuon Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Nuon Benchmark.cof](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/nuon/Nuon%20Benchmark.cof)** (3.0 MB, a program for Nuon DVD players)

Open it in RetroArch with the core Nuance. The core needs its own files `bios.cof`, `minibios.cof` and `minibiosX.cof` in the folder `nuance` of the system folder. They come with the emulator, not with this download.

A real player starts only signed discs. This file isn't signed and is for emulators.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4220 / your measured seconds. 42.2 seconds are full speed. |
| FPS | Nuance counts the console's time with the clock of the computer, so here the numbers show the speed of the emulator. Full speed shows 30 everywhere. They change a little from run to run. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `4CBB8D4C`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of Nuance (0.6.7), at 28 to 29 pictures a second.

It has not been run on a handheld or on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by VM Labs.

No library is linked in, and nothing of the SDK is in the file.
