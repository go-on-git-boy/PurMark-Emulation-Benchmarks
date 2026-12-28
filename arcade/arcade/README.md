# Arcade Benchmark, version 4

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Arcade Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/arcade/Arcade%20Benchmark.zip)** (7.5 MB, for the CPS-1 arcade board with a 12 MHz processor)

Unpack it once. Inside is the game, `megaman.zip`. **Keep that name and don't unpack that file.**

- **MAME 2003-Plus:** copy `megaman.zip` to your arcade games and start it.
- **FBNeo:** copy it to your arcade games **and also** to the folder `fbneo/patched` in RetroArch's system (BIOS) folder. Then start the one in your games.

If you own the old game with this file name, keep the two files in different folders, and take ours out of `fbneo/patched` to play the old one.

It plays by itself, needs no button or coin, and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page and the four scenes](pictures.png)

## Why the file is called megaman

Arcade emulators have no empty board for new games. They only know a fixed list of old games. This benchmark uses the place of "Mega Man: The Power Battle", which ran on a board with enough picture memory. **Nothing of that game is in it**: all chips hold our own data. It isn't made or approved by Capcom.

## The result page

| Name | Meaning |
|---|---|
| GAME FPS, LOWEST | Pictures a second in the board's own time, **not the speed of the emulator**. They should be 60. |
| YOUR SPEED 4200 / SECONDS | Divide 4200 by your measured seconds: that is the speed in per cent. |
| SAME RUN CHECK | A number made from everything that moves. **Version 4 has to show `58CC7A0E`**, in white. Red means another number. |

**Compare only results of the same version.** It can't show pictures that the emulator leaves out.

## Where it runs

- Full runs on a computer gave the right number and 60 pictures a second in FBNeo (x86 and arm64) and MAME 2003-Plus (x86).
- MAME 2003 and MAME 2000 were not tried.
- **Version 4 has only been tested on a computer.** [Version 3](version-3/) ran on an Anbernic RG35XX SP on 2026-12-27, in performance mode: full speed, with its right check number, 60 pictures a second.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, band, pictures and letters were made for this game.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

One part by others is linked into its sound program: helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).

## Versions

- **4:** fixes a split second of wrong cats in FLIGHT. Its check number is new, so don't compare it with version 3.
- **3:** [the version before](version-3/).
