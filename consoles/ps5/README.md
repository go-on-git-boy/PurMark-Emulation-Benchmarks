# PlayStation 5 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PS5 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/ps5/PS5%20Benchmark.zip)** (89 KB, for a PlayStation 5)

Unpack it. In the emulator SharpEmu open `PS5 Benchmark/eboot.bin`. The file has to keep this name and its folder. No system software and no other file is needed.

The first seconds are slower, because the emulator translates the programs of the graphics chip.

**This is far too heavy for an Anbernic RG35XX SP.** The game is meant for a computer. It needs a graphics chip that knows Vulkan.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the emulator gives the game the real time.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Full speed | What it loads |
|---|---|---|
| FLIGHT | 60 | a large land with rough rock, water, 100 ships with light trails; ships and hills throw shadows on the land |
| RACE | 60 | a course with 40 shining cars and their lamps, trees, a town, and a mirror that draws the course a second time to the back |
| CROWD | 60 | 225 jointed dancers, drawn twice because the floor mirrors them, beams and coloured lamps |
| BATTLE | 60 | 24 walking machines, a town around them, up to 9000 sparks, fire and smoke that light up the ground |

The picture has 3840 by 2160 points, with shadows, three lamps and rough surfaces for every point, darkened corners, a glow and smoothed edges. 48 voices of music and noises are mixed while playing. Each scene has 600 steps, 60 a second. A slow emulator leaves pictures out, but no steps, so the run always takes the same time.

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second by the console's clock, which SharpEmu lets run in real time, and the fewest in one second. Full speed shows 60 in every scene. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `8BEFA07F`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Three full runs on a computer gave the right number in SharpEmu (source of 24 December 2026, commit 895300e).

**No run with unchanged programs on a real graphics chip has been tried yet.** Our test computer has no graphics chip. Its software driver (Mesa lavapipe 25.2.8) has a fault that stops this game at the first picture, so we repaired the driver for the test. We also changed which colour format the emulator chooses for its window. The game itself wasn't changed.

- That computer reached less than one picture a second, so **full speed hasn't been seen yet**. The numbers in the picture above say nothing about the emulator.
- In BATTLE a full run there showed only two or three pictures. The two above come from a version that repeats this scene.
- With some Linux drivers the pictures can be too bright and pale. That comes from the colour format of the window, not from the game.
- On a computer that is far too slow the sound can stay silent for some seconds at the start of a scene.

It has not been run in Windows, in another emulator, or on a real console, which refuses a file that isn't signed by its maker. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with clang, lld and llvm 18.1.3, and python3. This gives exactly the `eboot.bin` in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Sony.

No library is linked in.
