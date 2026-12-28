# TurboGrafx-CD Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download TurboGrafx-CD Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/turbografx-cd/TurboGrafx-CD%20Benchmark.zip)** (8.8 MB, a disc for the TurboGrafx-CD / PC Engine CD (Super CD-ROM²) **with Arcade Card**, with our own start file)

## How to start it

Unpack the download. Emulators want a "system card" for discs. That is a program by the maker and isn't in this download. Our own small `gexpress.pce` is enough for this game.

- **You have no system card:** put `gexpress.pce` into the emulator's system folder and name it `syscard3.pce`. Take it away again when you get a real one.
- **You have a real `syscard3.pce`: don't replace it.** Put `gexpress.pce` beside it under its own name, and set the core's option "CD BIOS" to "Games Express" for this game (Beetle PCE and Beetle PCE Fast, tried with version 1).
- **The Arcade Card** is on by itself in the Beetle emulators. In Geargrafx set "CD-ROM Type" to "Arcade CD-ROM".

Then open `TurboGrafx-CD Benchmark.cue`. Loading takes about 17 seconds (Geargrafx: 25).

It plays by itself, needs no button, and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42.1 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE | **42.1 x 1000 / your measured seconds.** 1000 is full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. |
| SAME RUN CHECK | A number that shows whether every run is the same. **Version 2 has to show `EE64C3E3`.** Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on computers gave the right number and 60 pictures a second in Beetle PCE Fast, Beetle PCE, Beetle SuperGrafx and Geargrafx (x86), and in Beetle PCE Fast for arm64, with our start file.
- **Version 2 ran on an Anbernic RG35XX SP** on 2026-12-27, in performance mode: full speed, with the right check number, 60 pictures a second.
- Geargrafx plays the disc about 6 dB louder than the Beetle emulators.
- The console shows at most 16 sprites in one line. Where many figures meet, a part of a far one can be missing.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, stage, band, pictures, letters and start file were made for this game. No logo or program of the maker is in it, and the game isn't made or approved by NEC or Hudson Soft.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

One part by others is linked into it: small helpers of the llvm-mos compiler, under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
