# Vircon32 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Vircon32 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/vircon32/Vircon32%20Benchmark.zip)** (41 MB, a cartridge of 108 MB for the free fantasy console Vircon32)

Unpack it and open `Vircon32 Benchmark.v32`. No other file is needed. The emulator shows its own start picture first.

**The official core for 64-bit handhelds wants desktop OpenGL, which an Anbernic RG35XX SP doesn't have, so it can't start there.**

It plays by itself, needs no button and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| YOUR SPEED | **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. |
| SAME RUN CHECK | **Version 2 has to show `22DCF01F`** and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- A full run on a computer gave the right number in RetroArch's official x86 core of Vircon32 (December 2026).
- **Version 2 has not been run on a handheld yet.**

[Version 1](version-1/) is still here.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The license of the music is in the zip. It isn't made or approved by the maker of Vircon32.

Parts by others that are linked into it:

- the small headers video.h, audio.h and time.h of the [Vircon32 tools](https://github.com/vircon32/ComputerSoftware), Copyright Javier Carracedo ([3-Clause BSD license](vircon32-LICENSE.txt))
