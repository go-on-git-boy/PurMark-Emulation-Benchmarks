# MSX Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download MSX Benchmark.rom](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/msx/MSX%20Benchmark.rom)** (32 KB, for a first generation MSX with 60 pictures a second, 32 KB cartridge)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. Starting the computer comes before that.

blueMSX needs its own folders `Machines` and `Databases` in the system folder, as for every MSX game.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated computer's own time, so it can't know how long a run really took. At full speed it is 42.5 seconds. (The result page says 42, which is a little too short.)

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE | 42500 / your measured seconds. 42.5 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 2, 2, 2, 2. |
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `3C746828`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: blueMSX (commit 75de53a).

On one handheld, an Anbernic RG35XX SP with our own system, it ran in blueMSX at 99 % speed with the right CHECK: 42.9 seconds, full speed is 42.5, with at most 24 % of one processor core. The system files there were the free C-BIOS and blueMSX's own lists.

It has not been run on a real computer yet.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tune were all made for this game. No logo or program of the computer's maker is in it,
and the game isn't made or approved by the makers of the MSX computers.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
