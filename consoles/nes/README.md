# NES Benchmark, version 5

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download NES Benchmark.nes](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/nes/NES%20Benchmark.nes)** (768 KB, for the Nintendo Entertainment System / Famicom)

It is a cartridge with the MMC3 chip (mapper 4), which most emulators know.

It plays by itself, needs no button and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows the real time, so the game can't know how long a run really took. At full speed it takes 41.9 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED SECONDS | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. |
| YOUR SPEED | **Speed in per cent = 4193 / your measured seconds.** 41.9 seconds are 100 %. |
| NES FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves. **Version 5 has to show `02F0F0E0`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

All these full runs were made on computers, gave the right SAME RUN CHECK, and showed 60 pictures a second in every scene:

- FCEUmm: RetroArch's official x86 and arm64 cores
- Nestopia, Mesen and QuickNES: RetroArch's official x86 cores

**Version 5 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second.

It is made for consoles with 60 pictures a second (America, Japan). At 50 (Europe) the seconds are wrong and lines are torn. The scenes change the picture between two lines, counted in processor cycles. An emulator without exact timing shows torn lines there.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Nintendo.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **From the compiler:** multiply and divide helpers of llvm-mos (compiler-rt), [Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
