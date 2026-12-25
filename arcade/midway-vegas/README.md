# Midway Vegas Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Midway Vegas Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/midway-vegas/Midway%20Vegas%20Benchmark.zip)** (38 KB, for the Midway Vegas, an arcade board with a MIPS processor and 3dfx Voodoo 2 chips)

Unpack this zip, but not the zip in it. Put `gauntleg.zip` and the folder `gauntleg` side by side into MAME's rom folder, then `mame gauntleg`. In RetroArch open `gauntleg.zip`, with the folder `gauntleg` beside it.

**The names belong to other things.** MAME starts only games it knows, so ours uses the names of Gauntlet Legends. Nothing of that is inside. MAME warns about wrong check sums and starts it all the same. **If you have real files with these names, keep them, and don't put ours in their place.** The hard disk file is empty, but the board wants one. If MAME reports a "diff" error of the disk, delete `gauntleg.dif` in its folder `diff`: it belongs to another disk with this name.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 41.8 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it shows |
|---|---|
| FLIGHT | 170 aircraft over land and water |
| RACE | 36 cars on a road with houses and trees |
| CROWD | 50 figures and glowing crystals |
| BATTLE | 60 robots in a maze, explosions, moving light |

This is our [PC 3D Benchmark](../../computers/windows-pc-3d/) as a program for this board, set to what the board holds at 30 pictures a second. The board's own sound processor mixes the tune and the noises, with our own program.

## The result page

| Name | Meaning |
|---|---|
| 4176 / SECONDS | Divide 4176 by your measured seconds to get the speed in per cent. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 30 everywhere (29.9 is right too). |
| COULD DO | Pictures a second that the emulated board could draw if it didn't have to wait. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `783D72A1`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of MAME (0.289). In MAME 2016 the picture stays black.

It has not been run on a handheld or on a real board. This board is very heavy to emulate, and we don't expect an Anbernic RG35XX SP to reach full speed. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash ../midway-seattle/source/build.sh vegas OUTFOLDER` on Ubuntu 24.04 with gcc-mipsel-linux-gnu and python3. The source is in the folder of the [Midway Seattle Benchmark](../midway-seattle/). A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Midway.

No library is linked in.
