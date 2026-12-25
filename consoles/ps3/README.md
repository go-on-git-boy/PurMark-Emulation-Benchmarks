# PlayStation 3 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PS3 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/ps3/PS3%20Benchmark.zip)** (70 KB, for a PlayStation 3)

Unpack it.

- **RPCS3 with the console's system software installed:** just open `PS3 Benchmark.elf`. This way is untested. **Don't copy our file over the real `liblv2.sprx`.**
- **RetroArch with the core RPCS3, without that software:** make the folder `rpcs3/dev_flash/sys/external` in RetroArch's system folder, copy our `start-files/liblv2.sprx` into it, and open the game. The file is one line of text. RPCS3 only looks if a file with this name is there. Delete it before you install the real software.

The first start takes a while, because the emulator translates the program.

**This is far too heavy for an Anbernic RG35XX SP.** The game is meant for a computer.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the emulator gives the game the real time.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Full speed | What it loads |
|---|---|---|
| FLIGHT | 60 | a large land in two layers of texture, 40 ships with light trails; the small processors calculate the water and how rough it is, point by point |
| RACE | 60 | a course with shining cars, trees, a town, and a mirror that draws the course a second time to the back; the small processors calculate moving clouds |
| CROWD | 30 | 90 jointed dancers, drawn twice because the floor mirrors them, beams of light; the small processors calculate the light walls |
| BATTLE | 30 | 12 walking machines, a town around them, up to 2600 sparks; the small processors calculate fire and smoke |

The picture has 1280 by 720 points, with three lamps, rough surfaces and shine for every point, and a glow in seven steps. Five of the small processors calculate a picture of 512 by 512 points for every frame, and the sixth mixes 48 voices. Each scene has 600 steps, 60 a second. A slow emulator leaves pictures out, but no steps, so the run always takes the same time.

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second by the console's clock, which RPCS3 lets run in real time, and the fewest in one second. Full speed shows 60, 60, 30 and 30. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `69A4623E`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of RPCS3 (0.0.44), with its option for OpenGL. That computer had no graphics chip and reached only about 6 pictures a second, so **full speed hasn't been seen yet**.

It has not been run on a real console, in RPCS3 as a program of its own, or with Vulkan. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` with gcc-powerpc64-linux-gnu 13.3 (Ubuntu 24.04), python3, and a compiler for the small processors that `source/spu-compiler.sh` makes. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Sony.

No library is linked in.
