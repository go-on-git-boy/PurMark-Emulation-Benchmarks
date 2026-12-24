# PlayStation Benchmark, version 1

**[Download PlayStation Benchmark.zip](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/ps1/PlayStation%20Benchmark.zip)** (unpacked 1 MB, NTSC, 320x240)

For the first PlayStation. Unpack it, copy the folder `PlayStation Benchmark` to your PlayStation games and open `PlayStation Benchmark.cue`.
The `.bin` file has to stay next to it. `PlayStation Benchmark.exe` is the same program as a single file. Use it if your emulator doesn't start the disc.
PCSX-ReARMed needs no BIOS file for either.

It needs no button and no memory card, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it is 42 seconds.

![The four scenes and the result page](pictures.png)

## The scenes

Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. Each step is one new picture.

| Scene | Pictures a second | What it loads |
|---|---|---|
| FLIGHT | 60 | a landscape of 900 squares with textures near by and haze far away, 5 ships lit by three lamps with see-through trails, 36 large see-through clouds |
| RACE | 60 | a bending course, 10 cars, trees, houses and lamps, and a mirror that draws the course a second time to the back |
| CROWD | 30 | 17 jointed figures of 13 parts, lit and textured, that look for their way and push each other, shadows |
| BATTLE | 30 | 4 machines of 16 parts, 9 small ones, 200 sparks, and a wall that shows a film from the console's video unit |

All scenes play a tune on about 20 voices of the sound chip, with echo. The geometry unit calculates all corners, light and haze.
The game works with the hardware only and calls nothing in the console's BIOS. The disc is read only to load it.

It is made to be about as hard as a demanding game: in two exact emulators, the hardest picture of each scene takes about 57, 82, 89
and 82 % of the time that the console's processor has.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| PS1 FPS, lowest | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Version 1 should show 60, 60, 30 and 30. Less means that the emulated console itself was too slow, for example because of a setting for a slower processor. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `F59001C5`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out. It doesn't test reading the disc during play,
music tracks, memory cards or pictures in high resolution.

## Where it runs

All these full runs were made on computers and gave the expected results:

| Emulator | Started from |
|---|---|
| PCSX-ReARMed r26 (e18c574), RetroArch's official x86 core, without a BIOS file | disc and .exe |
| PCSX-ReARMed r26 (e18c574), arm64 build, without a BIOS file | disc |
| SwanStation, RetroArch's official x86 core, with OpenBIOS | disc |
| Beetle PSX 0.9.44.1 (82d96a3), RetroArch's official x86 core, with OpenBIOS | .exe |

- It has not been run on a handheld or on a real PlayStation yet.
- The disc doesn't have the license text and boot picture of the console's maker, because those are copyrighted. An unchanged console refuses
  such a disc, and so may emulators that use an original BIOS. Beetle PSX with OpenBIOS didn't start the disc, but it ran the `.exe`.
- OpenBIOS is the free BIOS of the PCSX-Redux project. It was used only for these tests and isn't part of the game.

## Build

`bash source/build.sh` on Ubuntu 24.04 with the packages `gcc-mipsel-linux-gnu` (12), `python3` and `python3-numpy`. This gives exactly
the three files in the zip. `bash source/build.sh OUTDIR -DPART=2` repeats one scene (0 to 3) without an end, for measuring.

## License

[PolyForm Noncommercial 1.0.0](../LICENSE): free for any noncommercial use, not for sale. [Bundling](../BUNDLING.md) with consoles and games is allowed.
Everything was made for this game: the program, landscape, course, pictures, letters, sounds, tune, film and disc. No library is linked into it.
