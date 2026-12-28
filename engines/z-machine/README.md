# Z-machine Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download z-machine-benchmark.zblorb](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/z-machine/z-machine-benchmark.zblorb)** (1.9 MB, for the Z-machine, the text machine of 1979 that Infocom's adventures run on)

Open it in any Z-machine player that knows version 5, for example Frotz or Gargoyle. For players that can't open Blorb files there is [z-machine-benchmark.z5](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/z-machine/z-machine-benchmark.z5), the same program without sound.

The window needs room for 60 letters in a line and 22 lines. Without colours the game uses reversed letters. Without timed input it runs as fast as it can and says so.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `0F0D2A0F`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on two computers gave the right number in SDL Frotz 2.54, and one in Bocfel, the Z-machine player of Gargoyle 2023.1. Bocfel needed about 42 seconds, SDL Frotz about 46. In SDL Frotz the last tune plays to its end on the result page, because it can't stop a tune.

It has not been run on a handheld.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and tunes were all made for our benchmark games. It isn't made or approved by the owners of Infocom's games.

No library is in the file.
