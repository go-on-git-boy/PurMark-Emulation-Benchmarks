# DS Benchmark, version 1

**[Download DS Benchmark.nds](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/handhelds/nds/DS%20Benchmark.nds)** (48 KB, for a Nintendo DS)

No BIOS or firmware file is needed in melonDS DS, DeSmuME and NooDS. The older core called `melonds` stays white without such files, so use melonDS DS.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.1 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 40 aircraft over hills with a forest of up to 2,000 trees, glowing exhausts |
| RACE | 28 cars on a road between houses and lamps |
| CROWD | 30 jointed figures (10 parts each) that chase and push each other between crates |
| BATTLE | 44 balls that hit each other, 200 sparks, 10 fires whose picture is calculated anew for every step, light beams, and the finished picture mixed with the one before it (the console's picture capture) |

All scenes: fog, 3D on the upper screen, a turned and scaled map with figures on the lower screen, 14 voices of sound. Up to 1,550 of the 2,048 polygons that the console can show in a picture. Each scene has 600 steps, one picture each.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4210 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `26E2B4B3`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of melonDS DS, and in the official cores of DeSmuME and NooDS.

It has not been run on a handheld or on a real DS. Nobody has listened to its sound yet, only its loudness was measured. The place for the maker's logo in the file is empty, so a real console's start program
would refuse it. Flash cards usually don't look.

## Build

`bash source/nds/build.sh "DS Benchmark.nds"` on Ubuntu 24.04 with gcc-arm-none-eabi (13.2.1), libnewlib-arm-none-eabi and python3. This gives exactly the file above.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, sound and letters were all made for this game. It isn't made or approved by Nintendo.

Parts by others that are linked into it:

- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
