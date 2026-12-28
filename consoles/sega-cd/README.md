# Sega CD Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Sega CD Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/sega-cd/Sega%20CD%20Benchmark.zip)** (7743 KB, unpacked 12 MB, for the Sega CD / Mega CD)

Unpack it and copy the folder `Sega CD Benchmark` to your Sega CD games. **Its three files `.cue`, `.bin` and `.gen` have to stay together.**

- **PicoDrive:** start `Sega CD Benchmark.cue`. It needs no BIOS.
- **Genesis Plus GX:** start `Sega CD Benchmark.gen`. This emulator only switches the CD unit on if you have your own BIOS file `bios_CD_U.bin` in its system folder.

If the page says "NO SEGA CD UNIT IS HERE", the CD unit wasn't switched on.

It plays by itself, needs no button and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED | How long the run took in the console's own time: 42.0 seconds. A slow emulator doesn't change this number. |
| YOUR SPEED | **Speed in per cent = 4207 / your measured seconds.** |
| SEGA CD FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. |
| SAME RUN CHECK | **Version 2 has to show `958CE090`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or how fast the emulator reads a disc.

## Where it runs

- Full runs on computers gave the right number in PicoDrive (x86 and arm64) and in Genesis Plus GX (with an empty stand-in for the BIOS file, not a real one).
- **It has not been run on a handheld yet**, nor on a real console.
- It is made for 60 pictures a second (America, Japan).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Sega.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked into it. The head of the cartridge contains the words "SEGA MEGA DRIVE", the console's mark for a cartridge. It is plain text.
