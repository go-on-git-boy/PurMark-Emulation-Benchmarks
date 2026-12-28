# ColecoVision Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ColecoVision Benchmark.col](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/colecovision/ColecoVision%20Benchmark.col)** (1 MB, for the ColecoVision)

It plays by itself, needs no button, and stays on its result page.

**The emulator needs the console's start program in its system folder** (`colecovision.rom` for Gearcoleco, `coleco.rom` for JollyCV). It is copyrighted and **not in this download**. We ran the game only with a small start program of our own (`source/mkstart.py`). **It is untested with the original.**

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 41.9 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | **4193 / your measured seconds.** 100 is full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 58 to 60. |
| SAME RUN CHECK | A number that shows whether every run is the same. **Version 3 has to show `79F81EA7`.** Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on computers gave the right number and 60 pictures a second in Gearcoleco 1.8.3 (x86 and arm64) and JollyCV 2.1.0 (x86), each with our own start program.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-27, in performance mode: full speed, with the right check number, 60 pictures a second.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, band, pictures and letters were made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by Coleco.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** pitch and loudness taken from [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

One part by others is linked into it: the small helper routines of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
