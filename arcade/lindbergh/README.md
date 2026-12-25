# Lindbergh Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Lindbergh Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/lindbergh/Lindbergh%20Benchmark.zip)** (55 KB, for the Sega Lindbergh, an arcade board made of PC parts with Linux, in the emulator linuxloader)

**For computers with an x86 processor and Linux only.** There is no linuxloader core for handhelds such as the Anbernic RG35XX SP.

Unpack it and open `lindbergh-benchmark.elf` in the RetroArch core linuxloader. No system file is needed.

- `linuxloader.ini` has to stay beside it. It sets the picture to 1360 by 768.
- **Set the core option Crosshair to disabled.** Otherwise the core draws a blue cross over the game.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What is in it |
|---|---|
| FLIGHT | 40 planes over an island with mountains, a lake, water with waves and a forest |
| RACE | 28 cars on a ring road through a city in the evening |
| CROWD | 560 people on a square with a bandstand, coloured lights, fireworks |
| BATTLE | 28 walking machines and 130 flying ones that shoot at each other in a canyon |

This is the same game as our [Wii U Benchmark](../../consoles/wii-u/): shadows, glowing light, reflections, uneven surfaces and smoothed edges, all in shaders of its own. Each scene has 630 steps with one picture each, so a slow computer takes longer for a run.

## The result page

| Name | Meaning |
|---|---|
| FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is full speed. |
| SPEED | The same in per cent of 60. |
| SCORE | 1000 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `BD92CB59`** and turns green. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in RetroArch's official x86 core of linuxloader (3.0.14). That computer had no graphics chip and reached only 2 to 4 pictures a second, a score of 56, so **full speed hasn't been seen yet**.

**It can't start on a real board as it is**, because the board's Linux is too old for it (it needs glibc 2.34). Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUT.elf` on Ubuntu 24.04 with gcc-multilib and the 32-bit packages of libgl-dev, libx11-dev and libxext-dev. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Sega.

No library is built in. It uses OpenGL, X11 and the C library of the system, and the emulator's own replacement for the board's sound library.
