# New 3DS Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download New 3DS Benchmark.3dsx](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/new-3ds/New%203DS%20Benchmark.3dsx)** (140 KB, for a New Nintendo 3DS)

No system file is needed. It is meant for the emulator Azahar.

**This console is too heavy for an Anbernic RG35XX SP.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.1 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 110 aircraft over hills with a forest of up to 2,000 trees, glowing exhausts |
| RACE | 72 cars on a road between houses and lamps |
| CROWD | 40 jointed figures (10 parts each) that chase and push each other between crates |
| BATTLE | 260 balls that hit each other, 1500 sparks, 24 fires whose picture is calculated anew for every step, light beams, and the finished picture laid over itself five more times so that bright things shine |

All scenes: two lights calculated for every point, fog, water, and the whole world drawn a second time from above on the lower screen. 14 voices of sound. Each scene has 600 steps, one picture each.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4210 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. Citra shows 60, 44.2, 30 and 30, because it doesn't switch on the faster processor. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `6261F411`** and "is right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in RetroArch's official x86 core of Azahar, with the option "New 3DS" on, as it is by default. **Use Azahar for this game.** Citra gives the same number, but fewer pictures.

It has not been run on a real console, where the sound may need the file `dspfirm.cdc` that home-made software usually asks for. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/3ds/build.sh "New 3DS Benchmark.3dsx" -DNEW3DS` with Docker, or inside the image devkitpro/devkitarm (devkitARM r68-1, libctru 2.7.0-1, citro3d 1.7.1-2). Two builds on the computer where it was made gave the same file.
We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, sound, letters and shader were all made for this game. It isn't made or approved by Nintendo.

Parts by others that are linked into it:

- [libctru](https://github.com/devkitPro/libctru) and [citro3d](https://github.com/devkitPro/citro3d), both under the zlib license
- the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception
