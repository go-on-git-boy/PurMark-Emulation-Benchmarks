# Vircon32 Benchmark, version 1

The newest one is [one folder up](../README.md). This old version stays for comparing old results.

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Vircon32 Benchmark.v32](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/vircon32/version-1/Vircon32%20Benchmark.v32)** (22.3 MB, a cartridge for the free fantasy console Vircon32)

No other file is needed. The emulator shows its own start picture first.

**The official core for 64-bit handhelds wants desktop OpenGL, which an Anbernic RG35XX SP doesn't have, so it can't start there.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. |
| CPU, GPU | How much of the console's processor and picture chip the heaviest picture of the scene took: 26, 51, 48 and 82 % and 95, 89, 97 and 47 %. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `90306D4E`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in RetroArch's official x86 core of Vircon32 (October 2026).

**It ran on an Anbernic RG35XX SP** on 2026-12-28 at full speed, with the right check number, with a core of our own that isn't in the core pack yet. The check number counts places, not colours.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, sounds and letters were all made for this game. It isn't made or approved by the maker of Vircon32.

Parts by others that are linked into it:

- the small headers video.h, audio.h, time.h and math.h of the [Vircon32 tools](https://github.com/vircon32/ComputerSoftware), Copyright Javier Carracedo ([3-Clause BSD license](vircon32-LICENSE.txt))
