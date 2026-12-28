# Galaksija Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Galaksija Benchmark.gal](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/galaksija/Galaksija%20Benchmark.gal)** (8 KB, for a Galaksija with 6 KB)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. Starting the computer comes before that.

No system file is needed, the emulator brings its own.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated computer's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS | Pictures a second in the computer's own time, **not the speed of the emulator**. They should be the numbers above.|
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `3F95`** and "right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: Galaksija 0.1.

In RetroArch switch on **Settings > Video > Synchronization > Sync to Exact Content Framerate (G-Sync, FreeSync)**. This core has no sound, so without the setting the game can run faster than the real computer. In our run without it, and without screen synchronization (VSync), it did.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 41.9 seconds from the first scene to the result page, full speed is 42, with at most 15 % of one processor core, in the core Galaksija. NextUI's pause menu doesn't open in it there.

It has not been run on a real computer yet.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, maze were all made for this game. The text pages use the letters built into the computer. No logo or program of the computer's maker is in it,
and the game isn't made or approved by the makers of the Galaksija.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
