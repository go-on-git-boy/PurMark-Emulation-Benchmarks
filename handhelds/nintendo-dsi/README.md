# DSi Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download DSi Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/nintendo-dsi/DSi%20Benchmark.zip)** (428 KB, for a Nintendo DSi, with our own start files)

Unpack it. In RetroArch with the core melonDS DS, copy the six files from `dsi-start-files` (241 MB, nearly all of it empty) into the system folder and open `DSi Benchmark.nds`. The core then starts as a DSi by itself.

**If you already have files with these names, keep them, and don't put ours in their place.** Ours are made by us, with nothing of Nintendo's in them. They are good for this game only, and ordinary DS games don't notice them.

The core writes its settings into `dsi_nand.bin`. That is normal.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42.1 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4210 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. |
| 2ND VIEW | Pictures a second of the processor's own 3D picture, about 35, 29, 20 and 20. It depends a little on the emulator and is no pass or fail. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `26E2B4B3`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of melonDS DS (1.4.0). The older core called `melonds` gives the same number, but draws the grass brown.

It has not been run on a handheld or on a real DSi, which wouldn't start it from its menu.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. The start files were made for this game too. It isn't made or approved by Nintendo.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
