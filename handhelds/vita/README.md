# PS Vita Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PS Vita Benchmark.vpk](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/vita/PS%20Vita%20Benchmark.vpk)** (66 KB, for the emulator Vita3K)

**Vita3K wants Sony's own system software to be installed before it starts any game** (see the emulator's help). It is not in this download. The game needs nothing from it: we ran it with empty folders in its place.

**This console is too heavy for an Anbernic RG35XX SP.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** this emulator gives the game the real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is full speed. |
| THE RUN TOOK | Real seconds from FLIGHT to the result page, 42 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `E2E5C054`** and "is right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

If it is slower than that, the run takes longer.

## Where it runs

A full run on a computer gave the right number in the official x86 libretro core of Vita3K (0.2.1). That computer had no graphics chip and reached only 2 to 7 pictures a second, so **full speed with pictures hasn't been seen**.

In a second test, inside RetroArch itself with empty folders in place of the system software, the core stopped at the start. We don't know why yet.

It has not been run on a real PS Vita. An error line about a missing font module is harmless.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, sound and letters were all made for this game. It isn't made or approved by Sony.

Parts by others that are linked into it:

- [libvita2d](https://github.com/xerpi/libvita2d), Copyright (c) 2015 Sergi Granell ([MIT license](libvita2d-LICENSE.txt))
- the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception
