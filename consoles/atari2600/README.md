# Atari 2600 Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Atari 2600 Benchmark.a26](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/atari2600/Atari%202600%20Benchmark.a26)** (512 KB, for the Atari 2600)

The figures are drawn for this console, with clear shapes and flat colors.

It plays by itself, needs no button and no system file, and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4206 / your measured seconds.** 42 seconds are 100 %.
- **The 60s** are fixed numbers. The console draws while the picture is sent, so it can't be late.
- **SAME RUN:** a number made from everything that moves. **Version 3 has to show `E0BCDC5F`** and RIGHT. WRONG means that the emulator calculated something differently.

The file was corrected on December 25, 2026: quieter sounds in CROWD, and faults in the first pictures of three scenes are gone.

**Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

Full runs on a computer gave the right number and 60 pictures a second in Stella 2014 (RetroArch's official x86 and arm64 cores) and in Stella 8 (official x86 core).

- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second.
- It has not been run on a real console, and nobody has listened to it yet.
- The cartridge type is 3E with 512 KB. Stella knows it, other emulators weren't tried.
- It is made for 60 pictures a second (America, Japan).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by Atari.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).
