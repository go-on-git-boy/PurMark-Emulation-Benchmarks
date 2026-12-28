# TADS Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download tads-benchmark.t3](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/tads/tads-benchmark.t3)** (414 KB, for TADS 3, a machine for text games)

Open it in QTads. Make the window wide enough for 60 letters, or the right edge of the picture is missing. "Please press a key" at the lower edge comes from QTads itself, and a key changes nothing.

**It doesn't work in Gargoyle.** The window of its TADS player stays black.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FPS | Pictures a second of **real time**. Full speed shows 9.9 or 10.0 everywhere. |
| SLOWEST PICTURE, MS | The longest time for one picture, in thousandths of a second. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `0F0D2A0F`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on two computers gave the right number and 10.0 pictures a second in QTads 3.4.0. The number is the same as in our [Z-machine Benchmark](../z-machine/), because the same things move.

It has not been run on a handheld.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and tunes were all made for our benchmark games. It isn't made or approved by the makers of TADS.

No library is in the file.
