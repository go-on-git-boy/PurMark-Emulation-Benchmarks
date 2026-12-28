# BREW Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download brew-benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/brew/brew-benchmark.zip)** (34 KB, for mobile phones with Qualcomm's BREW system, and the emulator wie)

**Don't unpack the download.** Open the zip in [wie](https://github.com/dlunch/wie) as it is.

Real phones start only signed programs. We haven't tried it on one.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is full speed, and one less in a second is normal. |
| THE RUN TOOK | Real seconds for the four scenes, 42.0 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `8BE01B17`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

When the machine is late, pictures are left out, but at most three in a row, so below 15 pictures a second the run takes longer.

## Where it runs

Five full runs in wie (its development version of December 2026) on a computer gave the right number, at 59.7 to 60 pictures a second.

It has not been run on a handheld or on a real phone, or in another emulator. We only checked that the emulator took all four tunes and started and stopped them at the right times.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Qualcomm.

Nothing of Qualcomm's development kit is in it.

Parts by others that are linked into it:

- the memory routines of the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
