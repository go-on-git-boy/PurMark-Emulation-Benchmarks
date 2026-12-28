# WIPI Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download wipi-benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/wipi/wipi-benchmark.zip)** (31 KB, for LG Telecom's phones in Korea with the system WIPI, and the emulator wie)

**Don't unpack the download.** Open the zip in [wie](https://github.com/dlunch/wie) as it is.

The phones of KTF want another form of program, which we haven't made.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is full speed, and one less in a second is normal. |
| THE RUN TOOK | Real seconds for the four scenes, 42.0 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `DD029536`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

When the machine is late, pictures are left out, but at most three in a row, so below 15 pictures a second the run takes longer.

## Where it runs

Three full runs in wie (its development version of December 2026) on a computer gave the right number, at 60 pictures a second. It is the same number as in our [DoJa Benchmark](../doja/) and [Java Phone Benchmark](../java-phone/), because the same things move.

It has not been run on a handheld, on a real phone or in another emulator. **Nobody has heard its tunes yet.** The emulator took all four and started and stopped them at the right times, but that computer had no device that plays them.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, sound and letters were all made for our benchmark games. It isn't made or approved by LG Telecom.

Parts by others that are linked into it:

- a few small routines of the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
