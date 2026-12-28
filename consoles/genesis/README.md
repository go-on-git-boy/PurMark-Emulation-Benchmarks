# Genesis Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Genesis Benchmark.gen](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/genesis/Genesis%20Benchmark.gen)** (4 MB, for the Sega Genesis / Mega Drive)

If your emulator wants another ending, rename the file to `.md` or `.bin`. The content is the same.

It plays by itself, needs no button and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED | How long the run took in the console's own time: 42.0 seconds. A slow emulator doesn't change this number. |
| YOUR SPEED | **Speed in per cent = 4207 / your measured seconds.** |
| GENESIS FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number that shows whether every run is the same. **Version 3 has to show `C4B9B7E0`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on computers gave the right number and 60 pictures a second in PicoDrive (x86 and arm64), Genesis Plus GX and BlastEm.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second.
- It is made for 60 pictures a second. At 50 (Europe) it runs slower, and the seconds are wrong.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Sega.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked into it. The head of the cartridge contains the words "SEGA MEGA DRIVE", the console's mark for a cartridge. It is plain text.
