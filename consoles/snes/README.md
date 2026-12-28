# SNES Benchmark, version 4

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download SNES Benchmark.sfc](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/snes/SNES%20Benchmark.sfc)** (2 MB, for the Super Nintendo or Super Famicom)

It is a cartridge with the **Super FX chip** (GSU-2, 64 KB of work RAM, no battery). An emulator without that chip can't run it.

It plays by itself, needs no button and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED | How long the run took in the console's own time: 42.0 seconds. |
| YOUR SPEED | **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number that shows whether every run is the same. **Version 4 has to show `88CE65BD`**. Another number means that the emulator calculated something differently. |

**Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on computers gave the right number and 60 pictures a second in Snes9x (x86 and arm64), Snes9x 2010, bsnes, Mesen-S and both SNES cores of Mednafen.
- **Version 4 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second.
- It is made for 60 pictures a second.
- The console shows at most 32 sprites or 34 tiles in one line. Where many figures meet, a far one can be partly missing.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Nintendo.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).
- **In the file, but not played:** [Meow](https://opengameart.org/content/meow) by IgnasD, [Cat Purr & Meow](https://opengameart.org/content/cat-purr-meow) by Kerzoven, [growl](https://opengameart.org/content/growl) (no name given) and [Group giggling](https://opengameart.org/content/group-giggling) by Nocturnal_Vanguard, all public domain (CC0).

One part by others is linked into it: small helpers of the llvm-mos SDK, under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
