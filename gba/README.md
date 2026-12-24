# GBA Benchmark, version 1

**[Download GBA Benchmark.gba](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/gba/GBA%20Benchmark.gba)** (192 KB, for the Game Boy Advance)

It plays by itself and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Buttons are only for the [harder level](#the-two-levels).

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game has no clock that shows
the real time, so it can't know how long a run really took. At full speed, each level takes 42.2 seconds.

![The four scenes and the result page of both levels](pictures.png)

## The two levels

Without a button it plays level 1. **If your emulator reaches 90 % speed or more there (46.8 seconds or less), press START on the result
page to go on to level 2.** LEFT and RIGHT on the title page choose the level at once.

| Scene | Pictures a second | Level 1 | Level 2 |
|---|---|---|---|
| FLIGHT | 60 | turning land with a new matrix on every line, sky, haze, 21 ships and saucers that all turn | view 45 % farther, a second turning layer of clouds, 31 ships and saucers, 92 snowflakes |
| RACE | 60 | a road bent anew on every line, haze, 11 cars and 33 trees, scaled | a course seen twice as far ahead, 22 cars and 66 trees |
| CROWD | 60 | 80 figures that run, jump and push each other, 12 crystals, four moving layers, a beam of light made of a window and blending | 108 figures that look at four times as many others, two beams |
| BATTLE | 30, level 2: 20 | a maze with textured walls, floor and ceiling, calculated by the processor point by point: 120 x 160 points, 14 robots, 24 sparks | 240 x 160 points, wall textures with four times the detail, 24 robots, 48 sparks |
| Sound | | 8 voices mixed by the processor at 13379 Hz | 12 voices at 26758 Hz |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. Each step is one new picture.

There is no level 3, because level 2 already brings the console close to its limit. With twice as much to do, the emulated console would only
show fewer pictures a second.

## The result page

| Name | Meaning |
|---|---|
| AT FULL SPEED | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = this time x 100 / your measured seconds.** The page does the first part of the sum for you. |
| GBA FPS, lowest | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Level 1 should show 60, 60, 60 and 30, level 2 60, 60, 60 and 20. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves. **Level 1 has to show `BFA46B1D` and level 2 `59E58809`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version and level.

It can't show the real speed without a watch, or pictures that the emulator leaves out. It doesn't test save memory, the link cable or the
clock in some cartridges.

## Where it runs

All these full runs were made on computers, without a BIOS file, and gave the right SAME RUN CHECK:

| Emulator | Levels |
|---|---|
| gpSP, RetroArch's official x86 core | 1 and 2 |
| gpSP v1.1.0 (6d362f6), arm64 build | 1 and 2 |
| mGBA, RetroArch's official x86 core | 1 and 2 |
| VBA Next, RetroArch's official x86 core | 1 and 2 |
| Beetle GBA, RetroArch's official x86 core | 1 and 2 |
| VBA-M, RetroArch's official x86 core | 1 |

- It has not been run on a handheld or on a real Game Boy Advance yet.
- The place for the maker's logo in the head of the cartridge is empty, because that logo is copyrighted. A real console refuses to start such a
  cartridge, and so may an emulator that starts with the original BIOS. Emulators without a BIOS file start it.

## Build

`bash source/build.sh "GBA Benchmark.gba"` on Ubuntu 24.04 with the packages `gcc-arm-none-eabi` (13.2.1), `python3` and `python3-pil`.
This gives exactly the file above. The new file goes to the folder where you start the command. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring, or
`-DLEVEL=2` to start at level 2.

## License

[PolyForm Noncommercial 1.0.0](../LICENSE): free for any noncommercial use, not for sale. [Bundling](../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game.

One part by others is linked into it: the divide helper of GCC's libgcc, under the GPL 3 with the
[GCC Runtime Library Exception](https://www.gnu.org/licenses/gcc-exception-3.1.html), which allows using it in programs with any license.
