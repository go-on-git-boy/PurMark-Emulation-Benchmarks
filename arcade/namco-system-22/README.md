# Namco System 22 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Namco System 22 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/namco-system-22/Namco%20System%2022%20Benchmark.zip)** (1.7 MB, for the Namco Super System 22, an arcade board of 1994 with an early kind of textured and shaded 3D)

Unpack this zip, but not the zip in it. Put `tokyowar.zip` into MAME's rom folder, then `mame tokyowar`. In RetroArch open `tokyowar.zip`.

**The names belong to another thing.** MAME starts only games it knows, so ours uses the names of Tokyo Wars. Nothing of that game is inside. MAME warns about wrong check sums, and a key takes you on. **If you have real files with these names, keep them, and don't put ours in their place.**

**There must be no `namcoc71.zip` in the same folder.** It holds Namco's program for the signal processor, and this game needs ours.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 41.8 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it shows |
|---|---|
| FLIGHT | 68 aircraft over land and water |
| RACE | 26 cars on a road with houses and trees |
| CROWD | 60 figures and glowing crystals |
| BATTLE | 38 robots in a maze, explosions, moving light |

The processor (68EC020) has no unit for broken numbers, so the game counts in whole ones. It only sends numbers of models and places, and the board's 3D chips turn, light and sort the models: up to about 11,000 polygons in a picture, and 237 sprites for trees, smoke, shadows, light and letters. The sound chip plays the tune and the noises, with small programs of our own.

Smoke and light have edges made of points, and where things touch, a corner can show in the wrong order for a moment. Both belong to the game, not to the emulator.

## The result page

| Name | Meaning |
|---|---|
| 4179 / SECONDS | Divide 4179 by your measured seconds to get the speed in per cent. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 29.9 everywhere, with 29.4 as the lowest of BATTLE. |
| COULD DO | Pictures a second that the emulated processor could prepare if it didn't have to wait: 33, 34, 33 and 63. MAME counts no time for the 3D chips. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `BDE0A634`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of MAME (0.289), and in the older core MAME 2016. MAME 2016 shows the same pictures, but plays no sound, and FLIGHT reaches only 24.6 pictures a second there.

It has not been run on a handheld or on a real board. A real board would not start it, because Namco's own program sits inside its signal processors. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUTFOLDER` on Ubuntu 24.04 with gcc, g++-m68k-linux-gnu and python3. This gives exactly the `tokyowar.zip` in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Namco.

No library is linked in.
