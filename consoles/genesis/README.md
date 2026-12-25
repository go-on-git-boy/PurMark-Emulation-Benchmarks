# Genesis Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Genesis Benchmark.gen](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/genesis/Genesis%20Benchmark.gen)** (1 MB, for the Sega Genesis / Mega Drive)

If your emulator wants another ending, rename the file to `.md` or `.bin`. The content is the same.

It plays by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed, it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

It is much heavier than version 1, and there are no levels to choose any more: the one run is what level 2 was before.
**Results of version 1 can't be compared with these.**

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 60 | land in perspective, turned and drawn by the processor point by point (160 x 80 points, 6 new ones a second), clouds at three speeds, 14 ships and saucers that turn, 16 flakes |
| RACE | 30 | a road bent anew on every line, with an interrupt before each line, 16 cars and 48 trees in 14 sizes |
| CROWD | 60 | 62 figures that run, jump and push each other, 8 crystals, a sky that waves in both directions, two beams of light: all 80 sprites of the console |
| BATTLE | 12 | a maze with textured walls, 152 columns of 128 lines, textures of 64 x 64 points, 20 robots, 28 sparks |

The sound processor (Z80) plays 5 voices of the FM chip, 3 tones, noise and sampled drums.

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

It can hardly get heavier, because it already brings the console close to its limit. With more to do, the emulated console would only show
fewer pictures a second.

## The result page

| Name | Meaning |
|---|---|
| AT FULL SPEED | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = this time x 100 / your measured seconds.** The page does the first part of the sum for you. |
| CONSOLE FPS, lowest | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60, 30, 60 and 12. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves and from the last pictures of the land and the maze. **Version 2 has to show `E5F27F51`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so **compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out. It doesn't test save memory, the 32X or the Sega CD.

## Where it runs

All these full runs were made on computers and gave the right SAME RUN CHECK:

- PicoDrive: RetroArch's official x86 core, and the arm64 build 2.01 (b0be121)
- Genesis Plus GX: RetroArch's official x86 core
- BlastEm: RetroArch's official x86 core

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.4 seconds from the first scene to the result page instead of 42, with at most 37 % of one processor core, in the core PicoDrive. It has not been run on a real console. It is made for consoles with 60 pictures a second (America, Japan). At 50
(Europe) it runs slower, and the seconds on the result page are wrong.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Genesis Benchmark.gen"` on Ubuntu 24.04 with the packages `gcc-m68k-linux-gnu` (13), `sdcc` (4.2), `python3` and
`python3-pil`. This gives exactly the file above. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring,
or `-DHEAVY=0` to make it as heavy as version 1.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No library is linked into it.

The head of the cartridge contains the words "SEGA MEGA DRIVE", because later consoles and some emulators refuse a cartridge without them. It is
plain text. No logo or program was copied, and the game isn't made or approved by Sega.
