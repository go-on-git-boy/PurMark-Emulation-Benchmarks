# Genesis Benchmark, version 1

**[Download Genesis Benchmark.gen](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/genesis/Genesis%20Benchmark.gen)** (1 MB, for the Sega Genesis / Mega Drive)

If your emulator wants another ending, rename the file to `.md` or `.bin`. The content is the same.

It plays by itself and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Buttons are only for the [harder level](#the-two-levels).

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed, each level takes 42 seconds.

![The four scenes of both levels, the title page and the result pages](pictures.png)

## The two levels

Without a button it plays level 1. **If your emulator reaches 90 % speed or more there (46.7 seconds or less), press START on the result
page to go on to level 2.** LEFT and RIGHT on the title page choose the level at once.

| Scene | Pictures a second | Level 1 | Level 2 |
|---|---|---|---|
| FLIGHT | 60 | land in perspective, turned and drawn by the processor point by point (80 x 64 points, 10 new ones a second), clouds at three speeds, 14 ships and saucers that turn | sees about 1.6 times as far, land of 160 x 80 points (6 new ones a second), 16 flakes |
| RACE | 60, level 2: 30 | a road bent anew on every line, with an interrupt before each line, 5 cars and 17 trees in 14 sizes | a course seen twice as far ahead, 16 cars and 48 trees |
| CROWD | 60 | 44 figures that run, jump and push each other, 8 crystals, a sky that waves in both directions, a beam of light | 62 figures and two beams, which uses all 80 sprites of the console |
| BATTLE | 15, level 2: 12 | a maze with textured walls, 128 columns of 128 lines, 14 robots, 20 sparks | 152 columns, textures with four times the detail, 20 robots, 28 sparks |
| Sound | | 4 voices of the FM chip, 3 tones, noise and sampled drums, played by the sound processor (Z80) | one voice and more notes on top |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

There is no level 3, because level 2 already brings the console close to its limit. With more to do, the emulated console would only show
fewer pictures a second.

## The result page

| Name | Meaning |
|---|---|
| AT FULL SPEED | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = this time x 100 / your measured seconds.** The page does the first part of the sum for you. |
| CONSOLE FPS, lowest | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Level 1 should show 60, 60, 60 and 15, level 2 60, 30, 60 and 12. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves and from the last pictures of the land and the maze. **Level 1 has to show `2507D39B` and level 2 `E5F27F51`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version and level.

It can't show the real speed without a watch, or pictures that the emulator leaves out. It doesn't test save memory, the 32X or the Sega CD.

## Where it runs

All these full runs of both levels were made on computers and gave the right SAME RUN CHECK:

- PicoDrive: RetroArch's official x86 core, and the arm64 build 2.01 (b0be121)
- Genesis Plus GX: RetroArch's official x86 core
- BlastEm: RetroArch's official x86 core

It has not been run on a handheld or on a real console yet. It is made for consoles with 60 pictures a second (America, Japan). At 50
(Europe) it runs slower, and the seconds on the result page are wrong.

## Build

`bash source/build.sh "Genesis Benchmark.gen"` on Ubuntu 24.04 with the packages `gcc-m68k-linux-gnu` (13), `sdcc` (4.2), `python3` and
`python3-pil`. This gives exactly the file above. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring, or `-DLEVEL=2`
to start at level 2.

## License

[PolyForm Noncommercial 1.0.0](../LICENSE): free for any noncommercial use, not for sale. [Bundling](../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. No library is linked into it.

The head of the cartridge contains the words "SEGA MEGA DRIVE", because later consoles and some emulators refuse a cartridge without them. It is
plain text. No logo or program was copied, and the game isn't made or approved by Sega.
