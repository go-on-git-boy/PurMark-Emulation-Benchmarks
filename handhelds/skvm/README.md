# Korean Phone Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Korean Phone Benchmark.jar](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/skvm/Korean%20Phone%20Benchmark.jar)** (27 KB, for SK Telecom's phones in Korea with the Java system SK-VM, and the emulator wie)

**Don't unpack the download.** Open it in [wie](https://github.com/dlunch/wie) as it is.

It is a lighter game than our [Java Phone Benchmark](../java-phone/), which reaches only about 3 pictures a second in wie.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures in the worst second of each scene. Full speed shows 16 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `319154D0`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

A slow device takes longer for a run.

## Where it runs

Three full runs in wie (its development version of December 2026) on a computer gave the right number, at full speed.

It has not been run on a handheld, on a real phone or in another emulator. **Nobody has heard its tunes yet.** The emulator took all four, but that computer had no device that plays them.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, sound and letters were all made for this game. It isn't made or approved by SK Telecom.

No library is in the file.
