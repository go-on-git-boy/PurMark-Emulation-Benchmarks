# Saturn Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Saturn Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/saturn/Saturn%20Benchmark.zip)** (285 KB, a disc with our own start file, for a Sega Saturn)

Unpack it and open the `.cue`.

- **Yabause** needs nothing else.
- **Beetle Saturn** wants a BIOS. Copy our `saturn-start.bin` into RetroArch's system folder twice, as `sega_101.bin` and as `mpr-17933.bin`.
- **Ymir** wants it as `saturn_bios.bin`, **Kronos** as `kronos/saturn_bios.bin`.

**If you already have files with these names, keep them, and don't put ours in their place.** Ours are made by us, with nothing of Sega's in them. It starts only discs of this simple kind, no bought games.

**A real BIOS and a real console won't start the disc,** because it doesn't have the maker's security code.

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

Both main processors, both picture chips and the sound processor work all the time. The game is made so that the console just holds 30 pictures a second. In RACE a near piece of grass at the lower right is missing now and then for a moment.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4204 / your measured seconds, in per cent. In Beetle Saturn the page shows 4214, because the console runs a little differently there. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 30 everywhere, or 29.7 in RACE in Beetle Saturn. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `43A7C386`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in the x86 cores of Beetle Saturn, Yabause, Ymir and Kronos. YabaSanshiro needs a player with OpenGL and some seconds for its start.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 62.9 seconds from the first scene to the result page, full speed is 42. That is 67 % speed, with at most 82 % of one processor core, in the core YabaSanshiro with our changes. It has not been run on a real console. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with gcc-sh-elf, gcc-m68k-linux-gnu and python3-numpy. `source/start-file/build.sh` makes the start file. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. The start file was made for this game too. The disc begins with the words "SEGA SEGASATURN", because the console asks for them. It isn't made or approved by Sega.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
