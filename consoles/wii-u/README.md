# Wii U Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Wii U Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/wii-u/Wii%20U%20Benchmark.zip)** (346 KB, for a Nintendo Wii U)

Unpack it. Open the `.rpx` in the emulator Cemu (File, Load). No system file and no keys are needed. The `.wuhb` is the same program for a real Wii U with Aroma, untested there.

**This is far too heavy for an Anbernic RG35XX SP.** The game is meant for a computer.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the emulator gives the game the real time.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What is in it | Triangles a picture, up to | More for the shadows, up to |
|---|---|---|---|
| FLIGHT | 40 planes in turns over an island with mountains, a lake, water with waves and a forest | 649,000 | 132,000 |
| RACE | 28 cars on a ring road through a city in the evening, seen from cameras that change | 143,000 | 62,000 |
| CROWD | 560 people with moving arms and legs on a square with a bandstand, houses around it, coloured lights, fireworks | 485,000 | 648,000 |
| BATTLE | 28 walking machines and 130 flying ones that shoot at each other in a canyon | 225,000 | 176,000 |

The shadows are drawn first, 2048 points wide, then the scene in 1280 by 720 with reflections of the sky, rough surfaces and a glow in five steps. Music and noises are calculated while playing. Each scene has 630 steps, 60 a second.

## The result page

| Name | Meaning |
|---|---|
| FPS | Pictures a second of **real time**. 60 is full speed. |
| SPEED | The same in per cent of 60. |
| SCORE | 1000 at full speed: 1000 x the geometric mean of FPS / 60 over the four scenes. More than that is possible only without the emulator's speed limit. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `BD92CB59`** and turns green. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in the official x86 libretro core of Cemu, with OpenGL. In Cemu 2.6 itself, with Vulkan, a test version that draws only every 45th picture gave the same number. That computer had no graphics chip and reached only one or two pictures a second, so **full speed hasn't been seen yet**.

It has not been run on a real console. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` with devkitPro (devkitPPC r51, wut 1.9.2), or with Docker alone. The shaders were translated beforehand with [CafeGLSL](https://github.com/Exzap/CafeGLSL). Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Nintendo.

Parts by others that are linked into it:

- [wut](https://github.com/devkitPro/wut), newlib and libgcc ([their licenses](LICENSES-LIBRARIES.txt))
