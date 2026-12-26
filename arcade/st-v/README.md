# ST-V Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ST-V Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/st-v/ST-V%20Benchmark.zip)** (186 KB, for the ST-V, an arcade board made of Saturn parts)

Unpack this zip, but not the two zips in it.

- **MAME:** put both into the rom folder, then `mame bakubaku`.
- **RetroArch, Beetle Saturn:** put `stvbios.zip` into the system folder and open `bakubaku.zip`.

**The names belong to other things.** Arcade emulators start only games they know, so ours uses the names of an existing one (Baku Baku Animal). Nothing of that game or of the board's real start program is inside. MAME warns about wrong check sums and starts it all the same. **If you have real files with these names, keep them, and don't put ours in their place.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 10 ships with wings and light trails over turned land with water, hills and 44 clouds, 200 to 300 sparks |
| RACE | a course with 12 cars, trees, houses, lamps, kerbs, a mirror and cloud ceiling |
| CROWD | 16 walking people with shadows between brick walls on a turned floor |
| BATTLE | 8 robots of many parts, 20 flying boxes, sparks, a film unpacked by the processor on the wall behind |

This is version 1 of our [Saturn Benchmark](../../consoles/saturn/) with the start of the arcade board. Its source is in `saturn-source`.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4204 / your measured seconds, in per cent. In Beetle Saturn the page shows 4214, because the console runs a little differently there. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 30 everywhere, or 29.7 in RACE in Beetle Saturn. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `43A7C386`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 cores of Beetle Saturn and MAME (0.289). MAME draws the far water in FLIGHT above the hills sometimes. Kronos doesn't recognize the file.

It has not been run on a handheld or on a real board. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with gcc-sh-elf, gcc-m68k-linux-gnu and python3-numpy. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Sega.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
