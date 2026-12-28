# Arcade Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Arcade Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/arcade/Arcade%20Benchmark.zip)** (7.5 MB, for the CPS-1 arcade board with a 12 MHz processor)

Unpack it once. Inside is the game, `megaman.zip`. **Keep that name and don't unpack that file.**

- **MAME 2003-Plus:** copy `megaman.zip` to your arcade games and start it.
- **FBNeo:** copy it to your arcade games **and also** to the folder `fbneo/patched` in RetroArch's system (BIOS) folder. Then start the one in your games.

If you own the old game with this file name, keep the two files in different folders, and take ours out of `fbneo/patched` to play the old one.

The same show as the [Dreamcast version](../../consoles/dreamcast/) of PurMark: same figures, places, camera and timing, at 60 pictures a second.

It plays by itself, needs no button or coin, and stays on its result page.
**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page and the four scenes](pictures.png)

## Why the file is called megaman

Arcade emulators have no empty board for new games. They only know a fixed list of old games. This benchmark uses the place of "Mega Man: The Power Battle", which ran on a board with enough picture memory. **Nothing of that game is in it**: all chips hold our own data. It isn't made or approved by Capcom.

## The scenes

| Scene | What happens |
|---|---|
| FLIGHT | a cat falls upward out of its own mouth |
| RACE | every car is driven by a smaller car, on a tongue |
| CROWD | the microphone tells the jokes, the comedian is its stand |
| BATTLE | the band plays at its own funeral, cats hang on the strings |

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- The board can't draw 3D, so it shows pictures that the Dreamcast version's own drawing program made: 384 x 224 points, 15 colors in each small block.
- Figures get a new picture every 5 to 12 steps and slide in between. Some haze, mist and drool is left out. Faint square patches show in some backdrops.
- A very short black pause between scenes. The sound is mono.

</details>

## The result page

| Name | Meaning |
|---|---|
| GAME FPS, LOWEST | Pictures a second in the board's own time, **not the speed of the emulator**. They should be 60. |
| YOUR SPEED 4200 / SECONDS | Divide 4200 by your measured seconds: that is the speed in per cent. |
| SAME RUN CHECK | A number made from everything that moves. **Version 3 has to show `D1C8591D`**, in white. Red means another number. |

**Compare only results of the same version.** It can't show pictures that the emulator leaves out.

## Where it runs

- Full runs on a computer gave the right number and 60 pictures a second in FBNeo (x86 and arm64) and MAME 2003-Plus (x86).
- MAME 2003 and MAME 2000 were not tried.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-27, in performance mode: full speed, with the right check number, 60 pictures a second. Version 1 ran on an Anbernic RG35XX SP in FBNeo, with its right check number: 42.8 seconds instead of 42.
- Nobody has listened to it yet.

<details>
<summary><b>Build</b></summary>

From `source/`, on Ubuntu 24.04 with gcc, gcc-m68k-linux-gnu, sdcc 4.2, python3, numpy, Pillow and ffmpeg (needs 1.5 GB):

    bash cutter/cut.sh dreamcast/source cuts
    ALL=1 bash cps/build.sh out

`out/megaman.zip` is exactly the file in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, band, pictures and letters were made for this game.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

One part by others is linked into its sound program: helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
