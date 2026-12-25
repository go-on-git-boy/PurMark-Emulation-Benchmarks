# DSi Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download DSi Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/nintendo-dsi/DSi%20Benchmark.zip)** (428 KB, for a Nintendo DSi, with our own start files)

Unpack it. In RetroArch with the core melonDS DS, copy the six files from `dsi-start-files` (241 MB, nearly all of it empty) into the system folder and open `DSi Benchmark.nds`. The core then starts as a DSi by itself.

**If you already have files with these names, keep them, and don't put ours in their place.** Ours are made by us, with nothing of Nintendo's in them. They are good for this game only, and ordinary DS games don't notice them.

The core writes its settings into `dsi_nand.bin`. That is normal.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.1 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 40 aircraft over hills with a forest of up to 2,000 trees, glowing exhausts |
| RACE | 28 cars on a road between houses and lamps |
| CROWD | 30 jointed figures (10 parts each) that chase and push each other between crates |
| BATTLE | 44 balls that hit each other, 200 sparks, 10 fires whose picture is calculated anew for every step, light beams, and the finished picture mixed with the one before it (the console's picture capture) |

The scenes take the same steps as in our [DS Benchmark](../nds/). What only the DSi can do is on the lower screen: its faster processor draws the scene from the other side as a second 3D picture, without the 3D chip.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4210 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. |
| 2ND VIEW | Pictures a second of the processor's own 3D picture, about 35, 29, 20 and 20. It depends a little on the emulator and is no pass or fail. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `26E2B4B3`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of melonDS DS (1.4.0). The older core called `melonds` gives the same number, but draws the grass brown.

It has not been run on a handheld or on a real DSi, which wouldn't start it from its menu. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/dsi/build.sh "DSi Benchmark.nds"` on Ubuntu 24.04 with gcc-arm-none-eabi (13.2.1) and python3. `source/dsi/start/` makes the start files. It needs the Python package cryptography and the source of melonDS, from which it reads how the storage is scrambled. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. The start files were made for this game too. It isn't made or approved by Nintendo.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
