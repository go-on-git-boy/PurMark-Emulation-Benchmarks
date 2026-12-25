# Namco System 23 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Namco System 23 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/namco-system-23/Namco%20System%2023%20Benchmark.zip)** (804 KB, for the Namco System 23, an arcade board of 1997 with a MIPS processor and Namco's own 3D chips)

Unpack this zip, but not the zip in it. Put `timecrs2.zip` into MAME's rom folder, then `mame timecrs2`. In RetroArch open `timecrs2.zip`.

**The names belong to another thing.** MAME starts only games it knows, so ours uses the names of Time Crisis II. Nothing of that game is inside. MAME warns about wrong check sums, and a key takes you on. **If you have real files with these names, keep them, and don't put ours in their place.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 41.7 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it shows |
|---|---|
| FLIGHT | 300 aircraft over land and water |
| RACE | 60 cars on a road with houses and trees |
| CROWD | 100 figures and glowing crystals |
| BATTLE | 40 robots in a maze, explosions, moving light |

This is our [PC 3D Benchmark](../../computers/windows-pc-3d/) as a program for this board, set to what the board holds at 30 pictures a second. The sound chip plays the tune and the noises, with our own program in the board's small second processor.

The far land shows its haze in six steps with visible edges, and smoke fades out in a pattern of points. Both belong to the game, not to the emulator.

## The result page

| Name | Meaning |
|---|---|
| 4171 / SECONDS | Divide 4171 by your measured seconds to get the speed in per cent. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 30 everywhere. |
| COULD DO | Pictures a second that the emulated processor could prepare if it didn't have to wait: 101, 94, 152 and 147. MAME counts no time for the 3D chips. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `D842837D`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of MAME (0.289). Much older versions of MAME draw this board incompletely. We know of no other emulator for it.

It has not been run on a handheld or on a real board. This board is very heavy to emulate, and we don't expect an Anbernic RG35XX SP to reach full speed. A real board would not start it, because our program doesn't set up its memory chips. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUTFOLDER` on Ubuntu 24.04 with gcc, gcc-mipsel-linux-gnu, gcc-h8300-hms and python3. This gives exactly the `timecrs2.zip` in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Namco.

No library is linked in.
