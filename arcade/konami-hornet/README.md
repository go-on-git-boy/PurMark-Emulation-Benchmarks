# Konami Hornet Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Konami Hornet Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/konami-hornet/Konami%20Hornet%20Benchmark.zip)** (1.8 MB, for the Konami Hornet, an arcade board of 1997 with a PowerPC, a SHARC signal processor and a 3dfx Voodoo)

Unpack this zip, but not the zip in it. Put `gradius4.zip` alone in a folder, then `mame gradius4 -rompath FOLDER`. In RetroArch open `gradius4.zip` with the current MAME core.

**The names belong to another thing.** MAME starts only games it knows, so ours uses the names of Gradius IV. Nothing of that game is inside. MAME warns about wrong check sums, and a key takes you on. **If you have real files with these names, keep them, and don't put ours in their place.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 47 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.7 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it shows |
|---|---|
| FLIGHT | 96 aircraft over land and water |
| RACE | 31 cars on a road with houses and trees |
| CROWD | 25 figures and glowing crystals |
| BATTLE | 54 robots in a maze, explosions, moving light |

The PowerPC plays the game and writes a list of models and places. A program of ours in the signal processor turns, lights and cuts them and drives the 3D chip. A picture has up to about 10,000 triangles, all with pictures on them, with haze, glass and glow.

Some letters have strokes of uneven width, and the picture is black for a moment between two scenes. That is the game's fault, not the emulator's.

## The result page

| Name | Meaning |
|---|---|
| 4266 / SECONDS | Divide 4266 by your measured seconds to get the speed in per cent. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 29.2 everywhere. |
| COULD DO | Pictures a second that the two emulated processors could prepare if they didn't have to wait: 38, 34, 32 and 76 in MAME 0.289. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `C76EED17`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 on two computers gave the right number.

**The older MAME cores 2010 and 2016 can't run it.** 2016 stops with an error, and 2010 wants another name for one of the files.

It has not been run on a handheld or on a real board. MAME gives the 3D chip little time of its own, so a real board might not draw everything in time. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUTFOLDER` on Ubuntu 24.04 with gcc, g++-powerpc-linux-gnu, gcc-m68k-linux-gnu and python3. This gives exactly the `gradius4.zip` in the download. The program for the signal processor needs no compiler, only our own assembler `sasm.py`.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Konami.

No library is linked in.
