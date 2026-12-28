# Atomiswave Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Atomiswave Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/atomiswave/Atomiswave%20Benchmark.zip)** (1.7 MB, for the Atomiswave, an arcade board made of Dreamcast parts)

Unpack this zip, but not the zips in it.

- **RetroArch, Flycast:** put `awbios.zip` into the folder `dc` of the system folder and open `dolphin.zip`.
- **MAME:** put both into the rom folder, then `mame dolphin`.

**The names belong to other things.** Arcade emulators start only games they know, so ours uses the names of an existing one (Dolphin Blue). Nothing of that game or of the board's real start program is inside. MAME warns about wrong check sums and starts it all the same. **If you have real files with these names, keep them, and don't put ours in their place.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a wide land, about 150 loudspeakers that bend, a sky that is painted while it plays, two see-through layers of mist |
| RACE | a road that is painted while it plays, cars from many small parts, shadows |
| CROWD | about 130 cats one by one, a breathing wall, see-through smoke, light rays |
| BATTLE | a stage with 4 musicians, 7 cats, 28 loudspeakers, calculated fire, many see-through lights over each other, shadows |

This is our [Dreamcast Benchmark](../../consoles/dreamcast/), version 3, on a cartridge: the same program, scenes, music and check number. Each scene lasts 10.5 seconds, with **60 pictures a second**.
There are no words in the scenes, only a bar that shows how far each one is.

**Results of version 1 can't be compared with these.** Version 1 made 30 pictures a second. There was no version 2 of this one, the number is that of the Dreamcast game.

## The result page

| Name | Meaning |
|---|---|
| YOUR SPEED 4200 / SECONDS | Divide 4200 by your measured seconds to get the speed in per cent. 42 seconds are 100 %. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 3 has to show `D4CAB48B`.** Another number means that the emulator calculated something differently. |

The file got quieter sounds in CROWD on December 25, 2026. The number and the version stay the same.

**Compare only results of the same version.**

If GAME FPS is below 60, look at Flycast's option "auto SH4 clock". It slows the board's processor down when the device is too slow.

## Where it runs

Full runs on a computer gave the right number and 60 pictures a second in the x86 cores of Flycast and MAME (0.289).

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 43.4 seconds from the first scene to the result page, full speed is 42.8, with at most 86 % of one processor core, in the core Flycast (update 7), with our own start file. **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 59.7 to 60 pictures a second.

It has not been run on a real board. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash ../../consoles/dreamcast/source/build.sh OUTFOLDER atomiswave` on Ubuntu 24.04 with gcc-sh4-linux-gnu, binutils-sh4-linux-gnu, gcc-arm-none-eabi and python3. The source is in the folder of the
[Dreamcast Benchmark](../../consoles/dreamcast/). This gives exactly the files of the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, cats, stage, pictures and letters were made for our benchmark games. It isn't made or approved by Sammy or Sega.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **The microphone's voice:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Trucks:** [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

The compiler adds a few arithmetic helpers from libgcc (GPL with the runtime library exception, which sets no conditions for the result).
