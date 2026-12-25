# Sega Model 2 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Sega Model 2 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/sega-model-2/Sega%20Model%202%20Benchmark.zip)** (1.3 MB, for the Sega Model 2A, an arcade board of 1994 with an Intel i960 processor and Sega's own 3D chips)

Unpack this zip, but not the zip in it. Put `vf2.zip` into MAME's rom folder, then `mame vf2`. In RetroArch open `vf2.zip`.

**The names belong to another thing.** MAME starts only games it knows, so ours uses the names of Virtua Fighter 2. Nothing of that game is inside. MAME warns about wrong check sums, and a key takes you on. **If you have real files with these names, keep them, and don't put ours in their place.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 48 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 43.5 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it shows |
|---|---|
| FLIGHT | 82 aircraft over land and water |
| RACE | 26 cars on a road with houses and trees |
| CROWD | 60 figures and glowing crystals |
| BATTLE | 44 robots in a maze, explosions, moving light |

This is our [PC 3D Benchmark](../../computers/windows-pc-3d/) as a program for this board, set to what the board holds at 28.8 pictures a second. The sound chip plays the tune and the noises, with our own program in the sound board's processor.

The far land shows its haze in six steps with visible edges, smoke and shadows are a pattern of points, and corners of things that touch can show in the wrong order for a moment. That belongs to the board and the game, not to the emulator.

## The result page

| Name | Meaning |
|---|---|
| 4349 / SECONDS | Divide 4349 by your measured seconds to get the speed in per cent. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 28.7 or 28.8 everywhere. |
| COULD DO | Pictures a second that the emulated processor could prepare if it didn't have to wait: 31, 36, 49 and 55. MAME counts no time for the 3D chips. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `93586158`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of MAME (0.289). We haven't tried it in another emulator.

It has not been run on a handheld or on a real board. This board is very heavy to emulate, and we don't expect an Anbernic RG35XX SP to reach full speed. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`I960=FOLDER bash source/build.sh OUTFOLDER` on Ubuntu 24.04 with gcc, gcc-m68k-linux-gnu and python3. `bash source/compiler.sh FOLDER` makes the compiler for the board's processor first, from GCC 3.4.6 and binutils 2.25 (also needs bison, flex and texinfo). This gives exactly the `vf2.zip` in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Sega.

No library is linked in.
