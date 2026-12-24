# Game Boy Benchmark, version 1

**[Download Game Boy Benchmark.gb](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/gb/Game%20Boy%20Benchmark.gb)** (128 KB, for the first Game Boy, in grey shades)

**It runs only in emulators that start without the console's own start program (boot ROM).** That program looks for the maker's logo in the
cartridge, and this file leaves the logo out on purpose, because it isn't ours. A real console refuses it for the same reason.

It plays by itself and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Buttons are only for the [harder level](#the-two-levels).

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed, each level takes 42.2 seconds.

![The title page, the four scenes and the result pages](pictures.png)

## The two levels

Without a button it plays level 1. **If your emulator reaches 90 % speed or more there (46.9 seconds or less), press START on the result
page to go on to level 2.** LEFT and RIGHT on the title page choose the level at once.

| Scene | Pictures a second | Level 1 | Level 2 |
|---|---|---|---|
| FLIGHT | 60 | land in perspective, every line moves by itself and changes its shades, ships, saucers, 24 flakes | land seen farther with squares half as wide, 40 flakes |
| RACE | 60, level 2: 30 | a road bent line by line, 6 cars and 8 trees in several sizes | seen nearly twice as far, 10 cars and 16 trees |
| CROWD | 60 | 16 figures that run, jump and push each other, parts of the picture that move at different speeds, water in waves | 20 figures |
| BATTLE | 15, level 2: 12 | a maze, one ray for each of 20 columns, robots | 40 rays |

FLIGHT, RACE and CROWD change place and shades between two lines of the picture. An emulator without exact timing shows torn lines there.
Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**Parts of some figures are missing at times.** The console can show only 10 sprites in one line. That is how it works and not a fault of the emulator.

There is no level 3, because level 2 already brings the console close to its limit. With more to do, the emulated console would only show
fewer pictures a second.

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = this time x 100 / your measured seconds.** |
| FPS, lowest | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Level 1 should show 60, 60, 60 and 15, level 2 60, 30, 60 and 12. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from everything that moves and from every ray of the maze. **Level 1 has to show `8ED76499` and level 2 `25293BC3`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version and level.

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself. It doesn't test the
functions of the Game Boy Color, save memory or other cartridge chips.

## Where it runs

All these full runs were made on computers in RetroArch's official x86 cores, and gave the right CHECK for both levels: Gambatte, SameBoy,
mGBA, Gearboy and VBA-M. In VBA-M, START on the result page did nothing in the test, so level 2 was started directly there.

It has not been run on a handheld or on a real console yet.

## Build

`bash source/build.sh "Game Boy Benchmark.gb"` on Ubuntu 24.04 with the packages `sdcc` (4.2), `python3` and `python3-pil`. This gives exactly
the file above. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring, or `-DLEVEL=2` to start at level 2.

## License

[PolyForm Noncommercial 1.0.0](../LICENSE): free for any noncommercial use, not for sale. [Bundling](../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. It isn't made or approved by Nintendo.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
