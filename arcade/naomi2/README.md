# Naomi 2 Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Naomi 2 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/naomi2/Naomi%202%20Benchmark.zip)** (1.7 MB, for the Naomi 2, a Naomi with a geometry chip and a second picture chip)

Unpack this zip, but not the two zips in it. In RetroArch with the core Flycast, put `naomi2.zip` into the folder `dc` of the system folder and open `wldrider.zip`. Don't use MAME: it doesn't draw what goes through the geometry chip.

**The names belong to other things.** Flycast starts only games it knows on this board, so ours uses the names of an existing one (Wild Riders). Nothing of that game or of the board's real start program is inside. **If you have real files with these names, keep them, and don't put ours in their place.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| YOUR SPEED 4200 / SECONDS | Divide 4200 by your measured seconds to get the speed in per cent. 42 seconds are 100 %. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 3 has to show `D4CAB48B`.** Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** [Version 1](version-1/) is a different benchmark.

If GAME FPS is below 60, look at Flycast's option "auto SH4 clock". It slows the board's processor down when the device is too slow.

The geometry chip only passes the picture on. It doesn't calculate any points itself, so this doesn't measure how fast an emulator does the geometry chip's own work.

## Where it runs

A full run on a computer gave the right number and 60 pictures a second in the x86 core of Flycast (2026-12-30).

It has not been run on an Anbernic RG35XX SP or a real board.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, cats, stage, pictures and letters were made for our benchmark games. It isn't made or approved by Sega.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **The microphone's voice:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Trucks:** [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

The compiler adds a few arithmetic helpers from libgcc (GPL with the runtime library exception, which sets no conditions for the result).
