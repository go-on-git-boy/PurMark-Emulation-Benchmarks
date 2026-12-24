# PlayStation Benchmark, version 2

**[Download PlayStation Benchmark.zip](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/ps1/PlayStation%20Benchmark.zip)** (unpacked 1.3 MB, NTSC, 320x240 and 640x240)

For the first PlayStation. Unpack it, copy the folder `PlayStation Benchmark` to your PlayStation games and open `PlayStation Benchmark.cue`.
The `.bin` file has to stay next to it. `PlayStation Benchmark.exe` is the same program as a single file. Use it if your emulator doesn't start the disc.
PCSX-ReARMed needs no BIOS file for either.

It plays by itself, needs no memory card and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the
results. Buttons are only for the [harder level](#the-two-levels).

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed, level 1 takes 42 seconds.

![The four scenes and the result page](pictures.png)

## The two levels

Without a button it plays level 1. **If your emulator reaches 90 % speed or more there (46.7 seconds or less), press START on the result
page to go on to level 2.** LEFT and RIGHT on the title page choose the level at once.

| | Level 1 | Level 2 |
|---|---|---|
| Picture | 320 x 240 | 640 x 240 |
| Textures | 64 x 64 each | 128 x 128 each |
| FLIGHT | land of 30 x 30 squares, 5 ships, 36 clouds | land of 36 x 36 squares, 7 ships, 42 clouds |
| RACE | 30 pieces of the course ahead, 14 in the mirror | 42 ahead, 20 in the mirror |
| CROWD | 17 figures, floor of 14 x 14 squares | 18 figures, floor of 20 x 20 squares |
| BATTLE | 13 machines, 200 sparks | 15 machines, 220 sparks |

There is no level 3, because level 2 already brings the console to its limit. With even more in the picture, the emulated console only
shows fewer pictures a second, and the emulator has no more to do than before.

## The scenes

Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. Each step is one new picture.
The numbers are those of level 1.

| Scene | Pictures a second | What it loads |
|---|---|---|
| FLIGHT | 60 | a landscape with textures near by and haze far away, ships lit by three lamps with see-through trails, large see-through clouds |
| RACE | 60 | a bending course, 10 cars, trees, houses and lamps, and a mirror that draws the course a second time to the back |
| CROWD | 30 | jointed figures of 13 parts, lit and textured, that look for their way and push each other, shadows |
| BATTLE | 30 | 4 machines of 16 parts, 9 small ones, sparks, and a wall that shows a film from the console's video unit |

All scenes play a tune on about 20 voices of the sound chip, with echo. The geometry unit calculates all corners, light and haze.
The game works with the hardware only and calls nothing in the console's BIOS. The disc is read only to load it.

## The result page

| Name | Meaning |
|---|---|
| AT FULL SPEED THIS RUN LASTS | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = this time x 100 / your measured seconds.** The page does the first part of the sum for you. |
| PS1 FPS, lowest | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Level 1 should show 60, 60, 30 and 30. Less means that the emulated console itself couldn't keep up, and then the time above gets longer too. At level 2 this is normal in exact emulators. |
| SAME RUN CHECK | A number made from everything that moves. **Level 1 has to show `F59001C5` and level 2 `13165293`**, and "as it should be". Another number means that the emulator calculated something differently. |

Emulators count the time of the console's picture unit differently. So at level 2, compare the speed in per cent and not the pictures a second:

| Level 2 in | PS1 FPS | Time at full speed |
|---|---|---|
| PCSX-ReARMed | 60, 60, 30, 30 | 42.0 seconds |
| SwanStation | 60, 55, 30, 30 | 42.5 seconds |
| Beetle PSX | 60, 30, 30, 23 | 54.3 seconds |

Compare only results of the same level. Level 1 has the same scenes as version 1.

It can't show the real speed without a watch, or pictures that the emulator leaves out. It doesn't test reading the disc during play,
music tracks or memory cards.

## Where it runs

All these full runs of both levels were made on computers and gave the right SAME RUN CHECK:

| Emulator | Started from |
|---|---|
| PCSX-ReARMed r26 (e18c574), RetroArch's official x86 core, without a BIOS file | disc, and .exe for level 2 |
| PCSX-ReARMed r26 (e18c574), arm64 build, without a BIOS file | disc |
| SwanStation, RetroArch's official x86 core, with OpenBIOS | disc |
| Beetle PSX 0.9.44.1 (82d96a3), RetroArch's official x86 core, with OpenBIOS | .exe |

- It has not been run on a handheld or on a real PlayStation yet.
- The disc doesn't have the license text and boot picture of the console's maker, because those are copyrighted. An unchanged console refuses
  such a disc, and so may emulators that use an original BIOS. Beetle PSX with OpenBIOS didn't start the disc, but it ran the `.exe`.
- OpenBIOS is the free BIOS of the PCSX-Redux project. It was used only for these tests and isn't part of the game.

## Build

`bash source/build.sh` on Ubuntu 24.04 with the packages `gcc-mipsel-linux-gnu` (12), `python3` and `python3-numpy`. This gives exactly
the three files in the zip. `bash source/build.sh OUTDIR -DPART=2` repeats one scene (0 to 3) without an end, for measuring, and
`-DLEVEL=2` starts at level 2.

## License

[PolyForm Noncommercial 1.0.0](../LICENSE): free for any noncommercial use, not for sale. [Bundling](../BUNDLING.md) with consoles and games is allowed.
Everything was made for this game: the program, landscape, course, pictures, letters, sounds, tune, film and disc. No library is linked into it.
