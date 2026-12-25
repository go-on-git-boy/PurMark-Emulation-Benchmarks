# DS Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download DS Benchmark.nds](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/nds/DS%20Benchmark.nds)** (77 KB, for a Nintendo DS)

No BIOS or firmware file is needed in melonDS DS, DeSmuME and NooDS. The older core called `melonds` stays white without such files, so use melonDS DS.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.1 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is heavier than in version 1. **Results of version 1 can't be compared.**

- Clouds, rain, snow, leaves, smoke, dust and fog, made of up to 128 turning, half see-through sprites in front of the 3D picture.
- Moving water, whose picture is calculated anew for every step, and three scenes with a little more in them than before.
- The lower screen has a second turned layer with clouds, and up to 128 sprites.
- The console's second processor works too: it calculates 12 more voices of strings and plays them as a stream.

By calculation this needs 14 to 59 % more of the processor than version 1, depending on the scene and the emulator.

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 42 aircraft over hills with a forest of up to 2,000 trees, glowing exhausts, layers of cloud, moving water |
| RACE | 31 cars in the rain on a road between houses and lamps, exhaust smoke, moving water, every picture mixed with the one before it (the console's picture capture) |
| CROWD | 36 jointed figures (10 parts each) that chase and push each other between crates, dust behind every one, banks of fog |
| BATTLE | 46 balls that hit each other, 210 sparks, 10 fires whose picture is calculated anew for every step, columns of smoke, light beams, every picture mixed with the one before it |

All scenes: fog, 3D on the upper screen, a turned and scaled map with figures on the lower screen, 14 voices of sound and the 12 strings. Up to 1,619 of the 2,048 polygons and 6,122 of the 6,144 corner points that the console can show in a picture. Each scene has 600 steps, one picture each.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4210 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 2 has to show `262C7C00`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of melonDS DS, in its ARM (arm64) core, and in the official cores of DeSmuME and NooDS.

In melonDS DS and DeSmuME it is far too heavy for an Anbernic RG35XX SP. By calculation one processor core there would have to be about 4 to 9 times as fast.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 43.4 seconds from the first scene to the result page, full speed is 42.1, with at most 96 % of one processor core, in the emulator DraStic, with sound and 60 pictures a second in every scene. DraStic isn't free, so it isn't in our core pack.

**Take the file of December 25, 2026 or later.** The one before stood still in DraStic after a few seconds. Scenes, version and check number are the same, only the program for the sound works in another way.

It has not been run on a real DS. Nobody has listened to its sound yet, only its loudness was measured. The place for the maker's logo in the file is empty, so a real console's start program
would refuse it. Flash cards usually don't look.

<details>
<summary><b>Build</b></summary>

`bash source/nds/build.sh "DS Benchmark.nds"` on Ubuntu 24.04 with gcc-arm-none-eabi (13.2.1) and python3. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, sound and letters were all made for this game. It isn't made or approved by Nintendo.

Parts by others that are linked into it:

- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
