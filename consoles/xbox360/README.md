# Xbox 360 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Xbox 360 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/xbox360/Xbox%20360%20Benchmark.zip)** (71 KB, for an Xbox 360)

Unpack it. In RetroArch with the core Xenia Edge, open `Xbox 360 Benchmark.xex`. No system software and no other file is needed. Xenia as a program of its own should open it too, which is untested. Leave the core option for async shader compilation on, as it is from the start.

The first seconds are slower, because the emulator translates the program.

**This is far too heavy for an Anbernic RG35XX SP.** The game is meant for a computer. It should have a graphics chip that knows Vulkan.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Also take the time with a watch, from the title page to the result page.** When the computer can't keep up, Xenia slows the console's clock down too, and the game can't notice that. At full speed it is 46 seconds. If yours took longer, the numbers on the result page are too high.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Full speed | What it loads |
|---|---|---|
| FLIGHT | 60 | a large land with rough rock, water, 44 ships with light trails; ships and hills throw shadows on the land |
| RACE | 60 | a course with 18 shining cars and their lamps, trees, a town, and a mirror that draws the course a second time to the back |
| CROWD | 30 | 99 jointed dancers, drawn twice because the floor mirrors them, beams and coloured lamps |
| BATTLE | 30 | 12 walking machines, a town around them, up to 3000 sparks, fire and smoke that light up the ground |

The picture has 1280 by 720 points, with shadows, moving lamps, rough surfaces, a glow and smoothed edges. 48 voices of music and noises are mixed by the processor. Each scene has 600 steps, 60 a second. A slow emulator leaves pictures out, but no steps.

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second by the console's clock, and the fewest in one second. Full speed shows 60, 60, 30 and 30. **On a slow computer they are too high,** see above. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `8ED175A2`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of Xenia Edge (20261208.0). That computer had no graphics chip and was far too slow, so **full speed hasn't been seen yet**.

It has not been run on a real console, which refuses a file that isn't signed by its maker. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with gcc-powerpc64-linux-gnu and python3. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Microsoft.

No library is linked in.
