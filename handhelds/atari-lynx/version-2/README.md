# Atari Lynx Benchmark, version 2

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Atari Lynx Benchmark.lnx](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/atari-lynx/version-2/Atari%20Lynx%20Benchmark.lnx)** (256 KB, for the Atari Lynx)

It plays by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows the real time, so the game can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 30, 30, 30 and 15. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Version 2 has to show `D3F34840`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs were made on computers in RetroArch's official x86 cores, and gave the right CHECK:

- **Handy:** starts it without a BIOS file.
- **Beetle Lynx** and **Gearlynx:** want the console's BIOS file (`lynxboot.img`). Only version 1 was tested with them, with a stand-in for that file, not with a real one.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.4 seconds from the first scene to the result page instead of 42.2, with at most 26 % of one processor core, in the core Handy. It has not been run on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No logo or start program of the console's maker was copied, and the
game isn't made or approved by Atari.

Two parts by others are in it:

- the file's head and its first small loader (203 bytes) from the [cc65](https://cc65.github.io/) library, Copyright (C) 2011 Karri Kaksonen, under the
  [zlib license](https://github.com/cc65/cc65/blob/master/LICENSE)
- multiply and divide helpers of the llvm-mos compiler (compiler-rt), under the [Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt)
