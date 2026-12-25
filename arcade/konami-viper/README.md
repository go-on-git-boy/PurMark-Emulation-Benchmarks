# Konami Viper Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Konami Viper Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/konami-viper/Konami%20Viper%20Benchmark.zip)** (79 KB, for the Konami Viper, an arcade board with a PowerPC processor and a 3dfx Voodoo 3 chip)

Unpack this zip, but not the zip in it. Put `kviper.zip` into MAME's rom folder, then `mame kviper`. In RetroArch open `kviper.zip`.

**The names belong to other things.** MAME starts only games it knows, so ours uses the names of the board's own start program, which all real Viper games need. Nothing of that is inside. MAME warns about wrong check sums and starts it all the same. **If you have real files with these names, keep them, and don't put ours in their place.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it shows |
|---|---|
| FLIGHT | 170 aircraft over land and water |
| RACE | 36 cars on a road with houses and trees |
| CROWD | 44 figures and glowing crystals |
| BATTLE | 40 robots in a maze, explosions, moving light |

This is our [PC 3D Benchmark](../../computers/windows-pc-3d/) as a program for this board, set to what the board holds at 30 pictures a second. The processor mixes the tune and the noises.

## The result page

| Name | Meaning |
|---|---|
| 4196 / SECONDS | Divide 4196 by your measured seconds to get the speed in per cent. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 30, 30, 30 and 29.2. |
| COULD DO | Pictures a second that the emulated board could draw if it didn't have to wait. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `B57483CC`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of MAME (0.289).

It has not been run on a handheld or on a real board. This board is very heavy to emulate, and we don't expect an Anbernic RG35XX SP to reach full speed. Nobody has listened to its sound yet, only its loudness was measured. A real board would not start it, because our program doesn't set up its memory chips.

<details>
<summary><b>Build</b></summary>

`bash ../midway-seattle/source/build.sh viper OUTFOLDER` on Ubuntu 24.04 with gcc-powerpc-linux-gnu and python3. The source is in the folder of the [Midway Seattle Benchmark](../midway-seattle/). A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Konami.

No library is linked in.
