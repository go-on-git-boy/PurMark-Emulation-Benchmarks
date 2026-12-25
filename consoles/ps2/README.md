# PlayStation 2 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PlayStation 2 Benchmark.elf](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/ps2/PlayStation%202%20Benchmark.elf)** (312 KB, for emulators and loaders that open a program directly)

No disc and no memory card are needed. In the emulator Play! no BIOS is needed either.

**This console is far too heavy for an Anbernic RG35XX SP.** The game is meant for stronger devices.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it loads |
|---|---|---|
| FLIGHT | 60 | a large land in two layers of texture, moving water that is sent to the picture chip again for every picture, 18 ships with shining hulls and light trails, clouds |
| RACE | 60 | a course with 12 shining cars, trees, a town, and a mirror that draws the course a second time to the back |
| CROWD | 30 | 36 jointed dancers of 11 parts, drawn twice because the floor mirrors them, 14 beams of light, falling sparks |
| BATTLE | 30 | 6 walking machines, a town around them, 900 pieces of fire and smoke in several layers |

All scenes: the vector unit turns and lights every point with three lamps, and the picture chip draws haze, see-through layers and a soft glow over the whole picture. Music and noises come from the 48 voices of the sound chip.
Each scene has 600 steps, 60 a second.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60, 60, 30 and 30. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `F1A33506`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in RetroArch's official x86 core of Play!, with the OpenGL driver "glcore".

- In RetroArch, Play! needs the OpenGL driver ("gl" or "glcore").
- It has not been run in PCSX2, which needs the console's own BIOS, or on a real console. There the scenes can look or run differently.
- Far ground can flicker. Play! has no smaller copies of textures, so the game uses none.
- Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with python3 and Docker. It uses the image ps2dev/ps2dev at a fixed version. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, shapes, sounds and letters were all made for this game. No code, logo or BIOS part of the maker is in it, and it isn't made or approved by Sony.

Parts by others that are linked into it:

- parts of [ps2sdk](https://github.com/ps2dev/ps2sdk), Copyright ps2dev, licensed under the [Academic Free License version 2.0](ps2sdk-LICENSE.txt)
- the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
