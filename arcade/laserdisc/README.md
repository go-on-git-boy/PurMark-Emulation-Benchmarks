# Laserdisc Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Laserdisc Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/laserdisc/Laserdisc%20Benchmark.zip)** (51.4 MB, for players of laserdisc arcade games such as Dragon's Lair)

Unpack it. In RetroArch with the core DirkSimple, copy the folder `DirkSimple` from `system` into the system folder. It only adds one game and replaces nothing. Then open `benchmark.ogv`. The film has to keep this name, because DirkSimple finds the game by it.

Daphne, Hypseus and MAME don't take a laserdisc game of our own.

It plays by itself, needs no button, and stays on its result page. A run takes **about 45 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 40 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it shows |
|---|---|
| FLIGHT | aircraft over land and water, five clips |
| RACE | cars on a road, five clips |
| CROWD | figures and glowing crystals, five clips |
| BATTLE | robots in a maze, five clips |

A small program steers a film. It jumps to another place in it 20 times and lays arrows, points and a bar over it. The film was recorded from our [Konami Viper Benchmark](../konami-viper/).

The film has 30 dark seconds at its end, which the game never shows. DirkSimple 0.3 can't jump any more once it has read to the end of a film.

## The result page

| Name | Meaning |
|---|---|
| 4000 / SECONDS | Divide 4000 by your measured seconds to get the speed in per cent. The 20 jumps add about one second. |
| GAME FPS, LOWEST | How many times a second the player called the game program. 60 is the most, about 59 is normal. |
| SAME RUN CHECK | A number made from the clips, arrows and points. It has to show **`E5F58AA8`** and "as it should be". |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of DirkSimple (0.3). It has not been run on a handheld. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUTFOLDER` makes the game program. For the film, build the Viper game with `-DFILM`, run it in MAME for 3300 pictures, and save each picture as `vi-N.ppm` and the sound as `vi.raw` (16 bit, stereo) in one folder. Then `bash source/build.sh OUTFOLDER THATFOLDER`. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by the makers of any laserdisc game.

No library is in it.
